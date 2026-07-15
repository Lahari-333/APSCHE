from fastapi.testclient import TestClient

from app.database import init_db
from app.main import app


client = TestClient(app)


def setup_module():
    init_db()


def test_generate_conversation_api():
    payload = {
        "description": "Sustainability in smart cities",
        "interests": ["green energy", "public transport"],
    }
    response = client.post("/generate-conversation", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "topics" in data
    assert "suggestions" in data
    assert data["session_id"] > 0


def test_invalid_request_returns_422():
    response = client.post("/generate-conversation", json={})
    assert response.status_code == 422


def test_fact_check_api(monkeypatch):
    monkeypatch.setattr(
        "app.services.fact_checker.fact_check",
        lambda query: {
            "query": query,
            "summary": "Solar energy is radiant light and heat from the Sun.",
            "status": "verified",
            "source_url": "https://example.com/solar",
        },
    )
    response = client.post("/fact-check", json={"query": "solar energy"})
    assert response.status_code == 200
    assert "summary" in response.json()


def test_feedback_api():
    response = client.post("/feedback", json={"suggestion": "Hello", "action": "like"})
    assert response.status_code == 200
    assert response.json()["action"] == "like"
