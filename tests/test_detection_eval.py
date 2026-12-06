"""Tests for bounding-box utilities, the detect workflow and the evaluation harness."""

from __future__ import annotations

import io
import json

from PIL import Image

from tests.test_assistant import DRIVING_JSON, FakeProvider
from vision_assistant import VisionAssistant, load_image
from vision_assistant.evaluation import evaluate
from vision_assistant.images import draw_boxes, to_pixel_box
from vision_assistant.schemas import ObjectDetections


def _png(size=(1000, 500), color="white") -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


def test_to_pixel_box_scales_and_repairs():
    assert to_pixel_box([100, 200, 500, 600], 1000, 500) == (200, 50, 600, 250)
    # swapped + out of range coordinates are repaired
    assert to_pixel_box([500, 600, 100, 1200], 1000, 500) == (600, 50, 1000, 250)
    assert to_pixel_box([1, 2, 3], 100, 100) is None
    assert to_pixel_box([10, 10, 10, 50], 100, 100) is None


def test_draw_boxes_draws_on_image():
    img = load_image(_png())
    out = Image.open(io.BytesIO(draw_boxes(img, [("car", [100, 100, 900, 900]), ("bad", [1, 2])])))
    assert out.size == (1000, 500)
    # left edge of the box at x=100 should no longer be white
    assert out.getpixel((100, 300)) != (255, 255, 255)


def test_detect_and_annotate():
    payload = {"objects": [{"label": "car", "box_2d": [100, 100, 600, 500]}]}
    provider = FakeProvider([json.dumps(payload)])
    assistant = VisionAssistant(provider)
    detections = assistant.detect_objects(_png())
    assert isinstance(detections, ObjectDetections) and detections.objects[0].label == "car"
    assert provider.calls[0]["schema"] is ObjectDetections
    assert assistant.annotate(_png(), detections).startswith(b"\x89PNG")


def test_evaluate_metrics(tmp_path):
    (tmp_path / "a.png").write_bytes(_png())
    labels = [
        {"image": "a.png", "overall_risk": "high", "traffic_light_state": "not_visible",
         "must_detect": ["pedestrian", "stop sign", "cyclist"]},
        {"image": "a.png", "overall_risk": "low"},
        {"image": "missing.png", "overall_risk": "low"},
    ]
    (tmp_path / "labels.json").write_text(json.dumps(labels))
    provider = FakeProvider([json.dumps(DRIVING_JSON), json.dumps(DRIVING_JSON)])

    report = evaluate(VisionAssistant(provider), tmp_path / "labels.json")
    m = report.metrics

    assert m["samples"] == 3
    assert m["valid_output_rate"] == 2 / 3          # missing file is recorded as a failure
    assert m["risk_accuracy"] == 0.5                # high==high, high!=low
    assert m["risk_within_one"] == 0.5              # high vs low is two levels apart
    assert m["traffic_light_accuracy"] == 1.0       # only the first sample has a label
    assert m["object_recall"] == 2 / 3              # pedestrian + stop sign found, cyclist not
    md = report.to_markdown()
    assert "risk_accuracy" in md and "missing.png" in md
