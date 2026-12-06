"""Offline tests: a fake provider stands in for Gemini/Ollama, so no API key is needed."""

from __future__ import annotations

import io
import json

import pytest
from PIL import Image

from vision_assistant import (
    Message,
    StructuredOutputError,
    VisionAssistant,
    VisionProvider,
    create_provider,
    load_image,
    parse_model_json,
)
from vision_assistant.config import _normalize_host
from vision_assistant.schemas import CabinAnalysis, DrivingSceneAnalysis, ImageDescription, ReasoningAnswer

DRIVING_JSON = {
    "scene_summary": "Urban intersection with a pedestrian crossing ahead.",
    "environment": {"weather": "clear", "lighting": "daylight", "road_type": "urban street", "road_condition": "dry"},
    "objects": [
        {"label": "pedestrian", "category": "pedestrian", "position": "crosswalk ahead",
         "distance": "near", "relevance": "high"},
    ],
    "traffic_signs": ["Stop sign"],
    "traffic_light_state": "not_visible",
    "hazards": [{"description": "Pedestrian in crosswalk", "severity": "high", "reasoning": "In ego path."}],
    "overall_risk": "high",
    "recommended_action": "Stop and yield to the pedestrian.",
    "confidence": 0.86,
}


class FakeProvider(VisionProvider):
    name = "fake"
    model = "fake-1"

    def __init__(self, replies: list[str]):
        self.replies = list(replies)
        self.calls: list[dict] = []

    def generate(self, messages, *, system=None, schema=None, temperature=0.2) -> str:
        self.calls.append({"messages": list(messages), "system": system, "schema": schema})
        return self.replies.pop(0)


@pytest.fixture
def image_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGBA", (3200, 1600), (200, 30, 30, 255)).save(buf, format="PNG")
    return buf.getvalue()


# -- images ----------------------------------------------------------------- #
def test_load_image_resizes_and_converts(image_bytes):
    img = load_image(image_bytes, max_side=800)
    assert img.mime_type == "image/jpeg"
    decoded = Image.open(io.BytesIO(img.data))
    assert max(decoded.size) == 800 and decoded.mode == "RGB"


def test_load_image_is_idempotent(image_bytes):
    img = load_image(image_bytes)
    assert load_image(img) is img


# -- parsing ---------------------------------------------------------------- #
def test_parse_plain_json():
    r = parse_model_json(json.dumps(DRIVING_JSON), DrivingSceneAnalysis)
    assert r.overall_risk == "high" and r.objects[0].category == "pedestrian"


def test_parse_fenced_json_with_prose():
    raw = "Sure! Here it is:\n```json\n" + json.dumps(DRIVING_JSON) + "\n```"
    assert parse_model_json(raw, DrivingSceneAnalysis).confidence == pytest.approx(0.86)


def test_parse_invalid_raises():
    with pytest.raises(StructuredOutputError):
        parse_model_json('{"scene_summary": "missing fields"}', DrivingSceneAnalysis)
    with pytest.raises(StructuredOutputError):
        parse_model_json("no json here", DrivingSceneAnalysis)


# -- workflows -------------------------------------------------------------- #
def test_driving_scene_sends_schema_and_image(image_bytes):
    provider = FakeProvider([json.dumps(DRIVING_JSON)])
    result = VisionAssistant(provider).analyze_driving_scene(image_bytes)

    assert isinstance(result, DrivingSceneAnalysis)
    call = provider.calls[0]
    assert call["schema"] is DrivingSceneAnalysis
    assert "driver-assistance" in call["system"]
    assert len(call["messages"][0].images) == 1


@pytest.mark.parametrize(
    ("method", "schema", "payload"),
    [
        ("describe", ImageDescription, {
            "caption": "A red square.", "detailed_description": "Solid red.", "key_objects": [],
            "text_in_image": [], "tags": ["red"]}),
        ("analyze_cabin", CabinAnalysis, {
            "summary": "Dashboard with a warning light.", "occupant_count": 0, "driver_state": "not_visible",
            "driver_observations": [], "safety_concerns": [], "assistant_message": "Tire pressure is low.",
            "dashboard_indicators": [{"name": "TPMS", "color": "amber", "meaning": "Low tire pressure",
                                      "urgency": "service_soon", "suggested_action": "Check tires."}]}),
    ],
)
def test_other_structured_workflows(image_bytes, method, schema, payload):
    provider = FakeProvider([json.dumps(payload)])
    result = getattr(VisionAssistant(provider), method)(image_bytes)
    assert isinstance(result, schema)


def test_reason_includes_question(image_bytes):
    payload = {"observations": ["red"], "reasoning_steps": ["it is red"], "answer": "Red",
               "confidence": 0.9, "uncertainties": []}
    provider = FakeProvider([json.dumps(payload)])
    result = VisionAssistant(provider).reason(image_bytes, "What colour is it?")
    assert isinstance(result, ReasoningAnswer)
    assert "What colour is it?" in provider.calls[0]["messages"][0].text


def test_chat_attaches_image_only_on_first_turn(image_bytes):
    provider = FakeProvider(["It is red.", "Yes, completely."])
    chat = VisionAssistant(provider).chat(image_bytes)
    chat.send("What colour?")
    chat.send("Is it all red?")

    second_call = provider.calls[1]["messages"]
    assert [m.role for m in second_call] == ["user", "assistant", "user"]
    assert len(second_call[0].images) == 1 and second_call[2].images == []
    assert len(chat.history) == 4


def test_chat_resume_from_history(image_bytes):
    provider = FakeProvider(["Sure."])
    chat = VisionAssistant(provider).chat(image_bytes, history=[("user", "Hi"), ("assistant", "Hello")])
    chat.send("Next?")
    msgs: list[Message] = provider.calls[0]["messages"]
    assert len(msgs[0].images) == 1 and msgs[-1].images == []


# -- config / factory ------------------------------------------------------- #
def test_normalize_host():
    assert _normalize_host("127.0.0.1:11434") == "http://127.0.0.1:11434"
    assert _normalize_host("http://localhost:11434/") == "http://localhost:11434"


def test_unknown_provider():
    with pytest.raises(ValueError):
        create_provider("nope")
