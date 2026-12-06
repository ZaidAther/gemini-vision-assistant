"""Structured output schemas.

These Pydantic models are sent to the model as a response schema, so the model
is constrained to return valid JSON in exactly this shape. Fields deliberately
have no default values: the Gemini response-schema format does not accept them.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["low", "medium", "high", "critical"]
Distance = Literal["near", "medium", "far", "unknown"]


# --------------------------------------------------------------------------- #
# General image understanding
# --------------------------------------------------------------------------- #
class ImageDescription(BaseModel):
    caption: str = Field(description="One-sentence caption of the image.")
    detailed_description: str = Field(description="A 3-6 sentence description of the scene.")
    key_objects: list[str] = Field(description="The most important objects visible.")
    text_in_image: list[str] = Field(description="Any legible text (signs, labels, screens). Empty if none.")
    tags: list[str] = Field(description="5-10 short lowercase tags.")


# --------------------------------------------------------------------------- #
# Vehicle perception (exterior / road scene)
# --------------------------------------------------------------------------- #
class DetectedObject(BaseModel):
    label: str = Field(description="What the object is, e.g. 'white sedan', 'pedestrian with stroller'.")
    category: Literal[
        "vehicle", "pedestrian", "cyclist", "traffic_sign", "traffic_light",
        "road_marking", "obstacle", "animal", "other",
    ]
    position: str = Field(description="Where it is relative to the ego vehicle, e.g. 'ego lane, ahead'.")
    distance: Distance
    relevance: Literal["low", "medium", "high"] = Field(
        description="How relevant it is to the ego vehicle's next driving decision."
    )


class Environment(BaseModel):
    weather: str
    lighting: str = Field(description="e.g. daylight, dusk, night with street lights, glare.")
    road_type: str = Field(description="e.g. urban street, highway, rural road, parking lot.")
    road_condition: str = Field(description="e.g. dry, wet, snow-covered, under construction.")


class Hazard(BaseModel):
    description: str
    severity: Severity
    reasoning: str = Field(description="Why this is a hazard, grounded in what is visible.")


class DrivingSceneAnalysis(BaseModel):
    scene_summary: str
    environment: Environment
    objects: list[DetectedObject]
    traffic_signs: list[str] = Field(description="Readable traffic signs and their meaning. Empty if none.")
    traffic_light_state: Literal["red", "yellow", "green", "off", "not_visible"]
    hazards: list[Hazard]
    overall_risk: Severity
    recommended_action: str = Field(description="What a careful driver should do next, in one sentence.")
    confidence: float = Field(description="Your confidence in this analysis from 0.0 to 1.0.")


# --------------------------------------------------------------------------- #
# In-cabin assistant
# --------------------------------------------------------------------------- #
class DashboardIndicator(BaseModel):
    name: str = Field(description="e.g. 'Check engine', 'Low tire pressure (TPMS)'.")
    color: Literal["red", "amber", "green", "blue", "white", "other"]
    meaning: str
    urgency: Literal["info", "service_soon", "stop_safely_now"]
    suggested_action: str


class CabinAnalysis(BaseModel):
    summary: str
    occupant_count: int = Field(description="Number of visible people. 0 if none or unclear.")
    driver_state: Literal["attentive", "distracted", "drowsy", "not_visible", "unknown"]
    driver_observations: list[str] = Field(
        description="Observable cues only (gaze direction, hands on wheel, phone use). No identity guesses."
    )
    dashboard_indicators: list[DashboardIndicator]
    safety_concerns: list[str]
    assistant_message: str = Field(
        description="A short, calm message the in-car voice assistant would say to the driver."
    )


# --------------------------------------------------------------------------- #
# Grounded visual reasoning
# --------------------------------------------------------------------------- #
class ReasoningAnswer(BaseModel):
    observations: list[str] = Field(description="Visual facts relevant to the question.")
    reasoning_steps: list[str] = Field(description="Short steps linking the observations to the answer.")
    answer: str
    confidence: float = Field(description="0.0 to 1.0.")
    uncertainties: list[str] = Field(description="What cannot be determined from the image. Empty if none.")


# --------------------------------------------------------------------------- #
# Object detection (bounding boxes)
# --------------------------------------------------------------------------- #
class BoundingBox(BaseModel):
    label: str = Field(description="Short object label, e.g. 'car', 'pedestrian', 'stop sign'.")
    box_2d: list[int] = Field(description="[ymin, xmin, ymax, xmax], each normalised to the range 0-1000.")


class ObjectDetections(BaseModel):
    objects: list[BoundingBox]
