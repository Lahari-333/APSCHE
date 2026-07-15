from app.services import topic_generator


def test_topic_generation_returns_non_empty_suggestions():
    suggestions = topic_generator.generate_topics(["AI", "healthcare"], ["ethics", "automation"])
    assert isinstance(suggestions, list)
    assert len(suggestions) == 3
    assert all(isinstance(item, str) and item for item in suggestions)
