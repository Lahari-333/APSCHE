from unittest.mock import Mock, patch

from app.services import fact_checker


def test_fact_checker_returns_summary():
    mocked = Mock()
    mocked.status_code = 200
    mocked.json.return_value = {
        "extract": "Artificial intelligence is a field of computer science.",
        "content_urls": {"desktop": {"page": "https://example.com/ai"}},
    }

    with patch("app.services.fact_checker.requests.get", return_value=mocked) as request:
        result = fact_checker.fact_check("Artificial intelligence")

    assert result["status"] == "verified"
    assert "computer science" in result["summary"]
    assert result["source_url"] == "https://example.com/ai"
    assert "headers" in request.call_args.kwargs


def test_fact_checker_uses_relevant_candidate_when_exact_page_is_missing():
    blockchain = Mock()
    blockchain.status_code = 200
    blockchain.json.return_value = {
        "title": "Blockchain",
        "extract": "A blockchain is a distributed ledger.",
        "content_urls": {"desktop": {"page": "https://example.com/blockchain"}},
    }
    ehr = Mock()
    ehr.status_code = 200
    ehr.json.return_value = {
        "title": "Electronic health record",
        "extract": "An electronic health record is a digital version of a patient's medical record.",
        "content_urls": {"desktop": {"page": "https://example.com/ehr"}},
    }

    with patch("app.services.fact_checker.requests.get", side_effect=[blockchain, ehr]):
        result = fact_checker.fact_check("blockchain in healthcare")

    assert result["status"] == "verified"
    assert "Blockchain in healthcare refers to" in result["summary"]
    assert "medical records" in result["summary"]
    assert result["source_url"] == "https://example.com/blockchain"


def test_fact_checker_rejects_irrelevant_search_match():
    missing = Mock()
    missing.status_code = 404

    candidate_missing = Mock()
    candidate_missing.status_code = 404

    search = Mock()
    search.status_code = 200
    search.json.return_value = {"query": {"search": [{"title": "Ariel Ekblaw"}]}}

    irrelevant = Mock()
    irrelevant.status_code = 200
    irrelevant.json.return_value = {
        "title": "Ariel Ekblaw",
        "extract": "Ariel Ekblaw is an aerospace architect.",
        "content_urls": {"desktop": {"page": "https://example.com/ariel"}},
    }

    with patch("app.services.fact_checker.requests.get", side_effect=[
        candidate_missing,
        candidate_missing,
        missing,
        candidate_missing,
        candidate_missing,
        candidate_missing,
        search,
        irrelevant,
    ]):
        result = fact_checker.fact_check("blockchain in healthcare")

    assert result["status"] == "offline_reference"
    assert "Ariel Ekblaw" not in result["summary"]


def test_fact_checker_handles_network_error():
    with patch("app.services.fact_checker.requests.get", side_effect=fact_checker.requests.RequestException):
        result = fact_checker.fact_check("Unusual unknown topic")

    assert result["status"] == "offline"


def test_fact_checker_uses_offline_reference_for_common_topic():
    with patch("app.services.fact_checker.requests.get", side_effect=fact_checker.requests.RequestException):
        result = fact_checker.fact_check("blockchain in healthcare")

    assert result["status"] == "offline_reference"
    assert "healthcare" in result["summary"]
