from app.services import event_analyzer


def test_event_analysis_returns_labels():
    result = event_analyzer.extract_event_themes("AI in healthcare and diagnostics")
    assert isinstance(result, list)
    assert 1 <= len(result) <= 3
    assert "AI" in result
