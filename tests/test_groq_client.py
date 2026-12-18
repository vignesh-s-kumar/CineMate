import pytest
from src.groq_client import _extract_json, get_api_key

def test_json_extraction():
    assert _extract_json('{"genres":["Comedy"]}')["genres"] == ["Comedy"]

def test_json_extraction_from_code_fence():
    assert _extract_json('```json\\n{"genres":[]}\\n```')["genres"] == []

def test_invalid_ai_json_rejected():
    with pytest.raises(ValueError):
        _extract_json("not json")

def test_missing_key_is_safe(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    # Streamlit secrets may be unavailable in a test process; function must return empty safely.
    assert get_api_key() == ""
