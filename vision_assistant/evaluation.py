"""Evaluate driving-scene perception against a small hand-labelled image set.

Label file format (JSON list), image paths relative to the label file:

    [
      {
        "image": "../samples/dashcam.jpg",
        "overall_risk": "high",
        "traffic_light_state": "not_visible",
        "must_detect": ["pedestrian", "stop sign"]
      }
    ]

Every key except "image" is optional. `must_detect` items are matched
case-insensitively against detected object labels, categories and traffic signs.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .assistant import VisionAssistant
from .providers import ProviderError

RISK_LEVELS = ["low", "medium", "high", "critical"]


@dataclass
class SampleResult:
    image: str
    ok: bool
    latency_s: float
    error: str | None = None
    risk_expected: str | None = None
    risk_predicted: str | None = None
    light_expected: str | None = None
    light_predicted: str | None = None
    detect_expected: list[str] = field(default_factory=list)
    detect_found: list[str] = field(default_factory=list)


@dataclass
class EvalReport:
    samples: list[SampleResult]

    def _rate(self, pairs: list[tuple[bool, bool]]) -> float | None:
        relevant = [hit for applicable, hit in pairs if applicable]
        return sum(relevant) / len(relevant) if relevant else None

    @property
    def metrics(self) -> dict[str, float | int | None]:
        ok = [s for s in self.samples if s.ok]
        expected = sum(len(s.detect_expected) for s in ok)
        found = sum(len(s.detect_found) for s in ok)
        return {
            "samples": len(self.samples),
            "valid_output_rate": len(ok) / len(self.samples) if self.samples else None,
            "risk_accuracy": self._rate(
                [(s.risk_expected is not None, s.risk_expected == s.risk_predicted) for s in ok]
            ),
            "risk_within_one": self._rate([
                (s.risk_expected is not None,
                 s.risk_predicted in RISK_LEVELS and s.risk_expected in RISK_LEVELS
                 and abs(RISK_LEVELS.index(s.risk_expected) - RISK_LEVELS.index(s.risk_predicted)) <= 1)
                for s in ok
            ]),
            "traffic_light_accuracy": self._rate(
                [(s.light_expected is not None, s.light_expected == s.light_predicted) for s in ok]
            ),
            "object_recall": found / expected if expected else None,
            "mean_latency_s": sum(s.latency_s for s in ok) / len(ok) if ok else None,
        }

    def to_markdown(self) -> str:
        def fmt(key: str, v) -> str:
            if v is None:
                return "n/a"
            if key == "mean_latency_s":
                return f"{v:.2f}s"
            return f"{v:.0%}" if isinstance(v, float) else str(v)

        lines = ["| Metric | Value |", "|---|---|"]
        lines += [f"| {k} | {fmt(k, v)} |" for k, v in self.metrics.items()]
        lines += ["", "| Image | Risk (exp → pred) | Light (exp → pred) | Detected | Error |", "|---|---|---|---|---|"]
        for s in self.samples:
            det = f"{len(s.detect_found)}/{len(s.detect_expected)}" if s.detect_expected else "-"
            lines.append(
                f"| {s.image} | {s.risk_expected or '-'} → {s.risk_predicted or '-'} "
                f"| {s.light_expected or '-'} → {s.light_predicted or '-'} | {det} | {s.error or ''} |"
            )
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {"metrics": self.metrics, "samples": [asdict(s) for s in self.samples]}


def evaluate(assistant: VisionAssistant, labels_path: str | Path, delay: float = 0.0) -> EvalReport:
    """Run the driving-scene workflow on every labelled image. `delay` (seconds) spaces out
    requests to stay under free-tier rate limits."""
    labels_path = Path(labels_path)
    labels = json.loads(labels_path.read_text(encoding="utf-8"))
    results: list[SampleResult] = []

    for i, item in enumerate(labels):
        if i and delay:
            time.sleep(delay)
        image_path = (labels_path.parent / item["image"]).resolve()
        start = time.perf_counter()
        try:
            scene = assistant.analyze_driving_scene(image_path)
        except (ProviderError, OSError) as exc:
            results.append(SampleResult(item["image"], ok=False, latency_s=time.perf_counter() - start, error=str(exc)))
            continue
        latency = time.perf_counter() - start

        haystack = " | ".join(
            [o.label for o in scene.objects] + [o.category for o in scene.objects] + scene.traffic_signs
        ).lower()
        expected = [t.lower() for t in item.get("must_detect", [])]
        results.append(
            SampleResult(
                image=item["image"],
                ok=True,
                latency_s=latency,
                risk_expected=item.get("overall_risk"),
                risk_predicted=scene.overall_risk,
                light_expected=item.get("traffic_light_state"),
                light_predicted=scene.traffic_light_state,
                detect_expected=expected,
                detect_found=[t for t in expected if t in haystack],
            )
        )
    return EvalReport(results)
