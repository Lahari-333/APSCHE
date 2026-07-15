from app.config import DEFAULT_EVENT_LABELS


def extract_event_themes(description: str, candidate_labels: list[str] | None = None) -> list[str]:
    labels = candidate_labels or DEFAULT_EVENT_LABELS
    text = description.lower()
    scored: list[tuple[int, str]] = []

    keyword_map = {
        "AI": ["ai", "artificial intelligence", "machine learning", "ml", "generative"],
        "healthcare": ["health", "patient", "medical", "clinical", "diagnostic", "hospital"],
        "blockchain": ["blockchain", "web3", "crypto", "ledger"],
        "education": ["education", "learning", "student", "school", "training"],
        "sustainability": ["sustainability", "green", "climate", "renewable", "carbon"],
        "robotics": ["robot", "automation", "autonomous"],
        "finance": ["finance", "fintech", "banking", "investment"],
        "cloud computing": ["cloud", "serverless", "aws", "azure", "gcp"],
        "cybersecurity": ["security", "cyber", "privacy", "threat"],
        "data science": ["data", "analytics", "statistics", "model"],
        "public health": ["public health", "community health", "epidemiology"],
        "entrepreneurship": ["startup", "founder", "venture", "business"],
    }

    for label in labels:
        label_key = label.lower()
        keywords = keyword_map.get(label, [label_key])
        score = sum(text.count(keyword.lower()) for keyword in keywords)
        if label_key in text:
            score += 2
        scored.append((score, label))

    ranked = [label for score, label in sorted(scored, key=lambda item: (-item[0], item[1])) if score > 0]
    if len(ranked) < 3:
        ranked.extend([label for label in labels if label not in ranked])
    return ranked[:3]
