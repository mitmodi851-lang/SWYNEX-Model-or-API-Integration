import json
from types import SimpleNamespace

import pytest

from analyzer import analyze_feedback, analyze_mock, parse_response

VALID = {
    "sentiment": "negative", "category": "bug", "urgency": "high",
    "summary": "App crashes on photo upload.", "suggested_reply": "Sorry about that - we're on it.",
}


class FakeClient:
    """Stands in for the Anthropic client so tests never hit the network."""
    def __init__(self, text):
        self.messages = SimpleNamespace(create=lambda **kw: SimpleNamespace(
            content=[SimpleNamespace(type="text", text=text)]))


def test_parse_plain_json():
    assert parse_response(json.dumps(VALID)) == VALID


def test_parse_strips_markdown_fences():
    assert parse_response("```json\n" + json.dumps(VALID) + "\n```") == VALID


def test_invalid_enum_rejected():
    bad = {**VALID, "sentiment": "angry"}
    with pytest.raises(ValueError):
        parse_response(json.dumps(bad))


def test_analyze_with_fake_client():
    assert analyze_feedback("App crashes", client=FakeClient(json.dumps(VALID))) == VALID


def test_empty_input_rejected():
    with pytest.raises(ValueError):
        analyze_feedback("   ", client=FakeClient("{}"))


def test_mock_categories():
    assert analyze_mock("It crashes constantly")["category"] == "bug"
    assert analyze_mock("I was charged twice")["category"] == "billing"
