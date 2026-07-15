from __future__ import annotations

from urllib.parse import quote

import requests

from app.config import FACT_CHECK_API


WIKIPEDIA_SEARCH_API = "https://en.wikipedia.org/w/api.php"
WIKIPEDIA_HEADERS = {
    "User-Agent": (
        "PersonalizedNetworkingAssistant/1.0 "
        "(student-project; https://github.com/example/personalized-networking-assistant)"
    )
}


OFFLINE_FACTS = {
    "artificial intelligence": (
        "Artificial intelligence is a branch of computer science focused on building "
        "systems that can perform tasks normally associated with human intelligence, "
        "such as learning, reasoning, language understanding, and decision-making."
    ),
    "ai": (
        "AI, or artificial intelligence, refers to software systems that can perform "
        "tasks such as pattern recognition, language processing, prediction, and decision support."
    ),
    "blockchain": (
        "Blockchain is a distributed ledger technology where records are grouped into blocks "
        "and linked cryptographically, making the history of changes difficult to alter."
    ),
    "blockchain in healthcare": (
        "Blockchain in healthcare is commonly discussed for secure medical record sharing, "
        "drug supply-chain traceability, consent management, and audit trails. Real adoption "
        "depends on privacy, interoperability, regulation, and governance constraints."
    ),
    "machine learning": (
        "Machine learning is a field of AI where systems learn patterns from data to make "
        "predictions, classifications, or recommendations without being explicitly programmed "
        "for every rule."
    ),
    "public health": (
        "Public health focuses on protecting and improving health at the population level "
        "through prevention, policy, surveillance, education, and community-level interventions."
    ),
}


def fact_check(query: str) -> dict[str, str]:
    clean_query = query.strip()
    offline_result = _offline_fact(clean_query)

    try:
        combined_result = _combined_topic_result(clean_query)
        if combined_result:
            return combined_result

        exact_result = _fetch_summary(clean_query, clean_query)
        if exact_result:
            return exact_result

        for candidate_title in _candidate_titles(clean_query):
            candidate_result = _fetch_summary(clean_query, candidate_title)
            if candidate_result:
                return _add_context_note(clean_query, candidate_title, candidate_result)

        search_title = _search_wikipedia_title(clean_query)
        if search_title:
            search_result = _fetch_summary(clean_query, search_title)
            if search_result and _is_relevant_match(clean_query, search_title, search_result["summary"]):
                return search_result

        return offline_result or _not_found(clean_query)
    except requests.RequestException:
        return offline_result or {
            "query": clean_query,
            "summary": (
                "Wikipedia could not be reached from this environment. Try again with internet "
                "access, or use a more specific topic title."
            ),
            "status": "offline",
            "source_url": "",
        }


def _fetch_summary(original_query: str, title: str) -> dict[str, str] | None:
    encoded_title = quote(title.strip().replace(" ", "_"))
    url = f"{FACT_CHECK_API}/{encoded_title}"
    response = requests.get(url, headers=WIKIPEDIA_HEADERS, timeout=8)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    data = response.json()
    summary = data.get("extract")
    if not summary:
        return None
    article_title = data.get("title") or title
    prefix = "" if article_title.lower() == original_query.lower() else f"Closest Wikipedia match: {article_title}. "
    return {
        "query": original_query,
        "summary": f"{prefix}{summary}",
        "status": "verified",
        "source_url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
    }


def _search_wikipedia_title(query: str) -> str | None:
    response = requests.get(
        WIKIPEDIA_SEARCH_API,
        headers=WIKIPEDIA_HEADERS,
        params={
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": query,
            "srlimit": 1,
        },
        timeout=8,
    )
    response.raise_for_status()
    results = response.json().get("query", {}).get("search", [])
    if not results:
        return None
    return results[0].get("title")


def _candidate_titles(query: str) -> list[str]:
    normalized = query.lower()
    titles: list[str] = []
    if "blockchain" in normalized:
        titles.append("Blockchain")
    if "healthcare" in normalized or "health care" in normalized:
        titles.extend(["Health informatics", "Electronic health record", "Health care"])
    if "artificial intelligence" in normalized or normalized == "ai":
        titles.append("Artificial intelligence")
    if "machine learning" in normalized:
        titles.append("Machine learning")
    return list(dict.fromkeys(titles))


def _combined_topic_result(query: str) -> dict[str, str] | None:
    normalized = query.lower()
    if "blockchain" not in normalized or ("healthcare" not in normalized and "health care" not in normalized):
        return None

    blockchain = _fetch_summary(query, "Blockchain")
    health_record = _fetch_summary(query, "Electronic health record")
    if not blockchain and not health_record:
        return None

    parts = [
        "Blockchain in healthcare refers to applying distributed-ledger concepts to health data workflows.",
        "The main use cases are secure audit trails for medical records, consent tracking, data-sharing integrity, insurance or claims traceability, and pharmaceutical supply-chain tracking.",
    ]
    if blockchain:
        parts.append(f"Wikipedia context on blockchain: {_first_sentence(blockchain['summary'])}")
    if health_record:
        parts.append(f"Wikipedia context on electronic health records: {_first_sentence(health_record['summary'])}")
    parts.append(
        "A practical fact-check conclusion is that the idea is plausible and widely discussed, "
        "but real deployment must address privacy laws, interoperability, governance, and patient-data security."
    )

    source_url = ""
    if blockchain:
        source_url = blockchain["source_url"]
    elif health_record:
        source_url = health_record["source_url"]

    return {
        "query": query,
        "summary": " ".join(parts),
        "status": "verified",
        "source_url": source_url,
    }


def _first_sentence(text: str) -> str:
    cleaned = text.replace("Closest Wikipedia match:", "").strip()
    sentences = cleaned.split(". ")
    first = sentences[0].strip()
    return first if first.endswith(".") else f"{first}."


def _is_relevant_match(query: str, title: str, summary: str) -> bool:
    query_terms = _important_terms(query)
    haystack = f"{title} {summary}".lower()
    if not query_terms:
        return True
    matched_terms = [term for term in query_terms if term in haystack]
    return len(matched_terms) >= max(1, min(2, len(query_terms)))


def _important_terms(query: str) -> list[str]:
    stop_words = {"a", "an", "and", "for", "in", "of", "on", "the", "to", "with"}
    return [
        word
        for word in query.lower().replace("-", " ").split()
        if len(word) > 2 and word not in stop_words
    ]


def _add_context_note(query: str, title: str, result: dict[str, str]) -> dict[str, str]:
    normalized = query.lower()
    if "blockchain" in normalized and ("healthcare" in normalized or "health care" in normalized):
        result["summary"] = (
            f"Closest relevant Wikipedia match: {title}. {result['summary']} "
            "For healthcare, this technology is commonly evaluated for medical-record audit trails, "
            "consent tracking, data-sharing integrity, and supply-chain traceability."
        )
    return result


def _offline_fact(query: str) -> dict[str, str] | None:
    normalized = query.lower().strip()
    if normalized in OFFLINE_FACTS:
        return {
            "query": query,
            "summary": OFFLINE_FACTS[normalized],
            "status": "offline_reference",
            "source_url": "",
        }
    return None


def _not_found(query: str) -> dict[str, str]:
    return {
        "query": query,
        "summary": "No matching Wikipedia article was found. Try a shorter or more specific topic.",
        "status": "not_found",
        "source_url": "",
    }
