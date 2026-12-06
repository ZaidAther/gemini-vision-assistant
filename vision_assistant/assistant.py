"""High-level workflows: description, VQA chat, driving-scene perception,
in-cabin analysis and grounded step-by-step reasoning."""

from __future__ import annotations

import json
import re
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from . import prompts
from .images import ImageInput, ImageSource, draw_boxes, load_image
from .providers import Message, ProviderError, VisionProvider
from .schemas import (
    CabinAnalysis,
    DrivingSceneAnalysis,
    ImageDescription,
    ObjectDetections,
    ReasoningAnswer,
)

T = TypeVar("T", bound=BaseModel)

_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)


class StructuredOutputError(ProviderError):
    """The model's reply could not be parsed into the expected schema."""


def parse_model_json(raw: str, schema: type[T]) -> T:
    """Parse a model reply into `schema`, tolerating code fences or stray prose."""
    text = _FENCE_RE.sub("", raw.strip())
    try:
        return schema.model_validate_json(text)
    except ValidationError:
        pass
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return schema.model_validate(json.loads(text[start : end + 1]))
        except (ValidationError, json.JSONDecodeError) as exc:
            raise StructuredOutputError(
                f"Model output did not match {schema.__name__}: {exc}"
            ) from exc
    raise StructuredOutputError(f"Model output was not JSON: {raw[:200]!r}")


class VisionAssistant:
    def __init__(self, provider: VisionProvider, temperature: float = 0.2, max_image_side: int = 1600):
        self.provider = provider
        self.temperature = temperature
        self.max_image_side = max_image_side

    # -- helpers ----------------------------------------------------------- #
    def prepare(self, image: ImageSource | ImageInput) -> ImageInput:
        return load_image(image, max_side=self.max_image_side)

    def _structured(self, image, prompt: str, schema: type[T], system: str) -> T:
        msg = Message("user", prompt, [self.prepare(image)])
        raw = self.provider.generate([msg], system=system, schema=schema, temperature=self.temperature)
        return parse_model_json(raw, schema)

    # -- workflows --------------------------------------------------------- #
    def describe(self, image) -> ImageDescription:
        return self._structured(image, prompts.DESCRIBE_TASK, ImageDescription, prompts.GENERAL_SYSTEM)

    def analyze_driving_scene(self, image) -> DrivingSceneAnalysis:
        return self._structured(image, prompts.DRIVING_TASK, DrivingSceneAnalysis, prompts.DRIVING_SYSTEM)

    def analyze_cabin(self, image) -> CabinAnalysis:
        return self._structured(image, prompts.CABIN_TASK, CabinAnalysis, prompts.CABIN_SYSTEM)

    def reason(self, image, question: str) -> ReasoningAnswer:
        return self._structured(image, f"Question: {question}", ReasoningAnswer, prompts.REASONING_SYSTEM)

    def detect_objects(self, image) -> ObjectDetections:
        """2D object detection with boxes as [ymin, xmin, ymax, xmax] normalised to 0-1000."""
        return self._structured(image, prompts.DETECT_TASK, ObjectDetections, prompts.DETECT_SYSTEM)

    def annotate(self, image, detections: ObjectDetections) -> bytes:
        """Return a PNG of `image` with the detected boxes drawn on it."""
        return draw_boxes(self.prepare(image), [(o.label, o.box_2d) for o in detections.objects])

    def ask(self, image, question: str) -> str:
        """Single-shot visual question answering (free-form text)."""
        msg = Message("user", question, [self.prepare(image)])
        return self.provider.generate([msg], system=prompts.GENERAL_SYSTEM, temperature=self.temperature)

    def chat(self, image, history: list[tuple[str, str]] | None = None) -> VisionChat:
        """Start (or resume) a conversation about `image`.

        `history` is an optional list of prior ("user" | "assistant", text) turns,
        e.g. restored from a web session.
        """
        chat = VisionChat(self, self.prepare(image))
        for i, (role, text) in enumerate(history or []):
            images = [chat.image] if i == 0 and role == "user" else []
            chat.history.append(Message(role, text, images))  # type: ignore[arg-type]
        return chat


class VisionChat:
    """Multi-turn conversation about one image. The image is attached to the
    first user turn only, so follow-up questions keep full visual context
    without re-uploading it in the prompt text."""

    def __init__(self, assistant: VisionAssistant, image: ImageInput):
        self.assistant = assistant
        self.image = image
        self.history: list[Message] = []

    def send(self, question: str) -> str:
        images = [self.image] if not self.history else []
        user_msg = Message("user", question, images)
        reply = self.assistant.provider.generate(
            [*self.history, user_msg],
            system=prompts.GENERAL_SYSTEM,
            temperature=self.assistant.temperature,
        )
        self.history.extend([user_msg, Message("assistant", reply)])
        return reply

    def reset(self) -> None:
        self.history.clear()
