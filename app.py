"""Streamlit UI for the multimodal vision assistant.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import json
import time

import streamlit as st
import streamlit.components.v1 as components

from vision_assistant import PROVIDERS, ProviderError, Settings, VisionAssistant, create_provider
from vision_assistant.schemas import (
    CabinAnalysis,
    DrivingSceneAnalysis,
    ImageDescription,
    ObjectDetections,
    ReasoningAnswer,
)

st.set_page_config(page_title="Vision Assistant", page_icon="🚗", layout="wide")

SEVERITY_BADGE = {"low": "🟢 low", "medium": "🟡 medium", "high": "🟠 high", "critical": "🔴 critical"}
URGENCY_BADGE = {"info": "ℹ️ info", "service_soon": "🟡 service soon", "stop_safely_now": "🔴 stop safely now"}

settings = Settings.from_env()


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.header("⚙️ Settings")
    provider_name = st.selectbox(
        "Provider", PROVIDERS, format_func=lambda p: {"gemini": "Gemini (cloud)", "ollama": "Ollama (local Llama)"}[p]
    )
    default_model = settings.gemini_model if provider_name == "gemini" else settings.ollama_model
    model = st.text_input("Model", value=default_model)
    temperature = st.slider("Temperature", 0.0, 1.0, settings.temperature, 0.05)
    if provider_name == "gemini" and not settings.gemini_api_key:
        st.warning("Set `GEMINI_API_KEY` in `.env`. Get a free key at https://aistudio.google.com/apikey")
    st.divider()
    st.caption(
        "⚠️ Research / portfolio demo. Not a certified safety system. Never rely on it for real driving decisions."
    )


@st.cache_resource(show_spinner=False)
def get_assistant(provider: str, model_name: str, temp: float) -> VisionAssistant:
    return VisionAssistant(
        create_provider(provider, settings, model_name), temperature=temp, max_image_side=settings.max_image_side
    )


def run(fn, *args):
    """Call a model workflow, show errors nicely, and return (result, seconds)."""
    try:
        assistant = get_assistant(provider_name, model, temperature)
        start = time.perf_counter()
        with st.spinner(f"Asking {provider_name}:{model} ..."):
            result = fn(assistant, *args)
        return result, time.perf_counter() - start
    except ProviderError as exc:
        st.error(str(exc))
    except Exception as exc:  # surface unexpected errors instead of a blank page
        st.exception(exc)
    return None, 0.0


def json_download(result, name: str) -> None:
    st.download_button("⬇️ Download JSON", result.model_dump_json(indent=2), f"{name}.json", "application/json")


# --------------------------------------------------------------------------- #
# Image input
# --------------------------------------------------------------------------- #
st.title("🚗 Multimodal Vision Assistant")
st.write(
    "Upload an image to get descriptions, ask visual questions, or run structured "
    "**vehicle-perception** and **in-cabin** analysis with Gemini Vision."
)

col_in, col_out = st.columns([1, 2], gap="large")

with col_in:
    source = st.radio("Image source", ["Upload", "Camera"], horizontal=True)
    file = (
        st.file_uploader("Image", type=["jpg", "jpeg", "png", "webp"])
        if source == "Upload"
        else st.camera_input("Take a photo")
    )
    if file is None:
        st.info("Add an image to begin. Try a dashcam frame, a street photo or a car dashboard.")
        st.stop()

    image_bytes = file.getvalue()
    st.image(image_bytes, use_container_width=True)

# Reset the chat whenever a new image arrives.
image_key = hash(image_bytes)
if st.session_state.get("image_key") != image_key:
    st.session_state.image_key = image_key
    st.session_state.chat_history = []


# --------------------------------------------------------------------------- #
# Renderers
# --------------------------------------------------------------------------- #
def render_description(r: ImageDescription) -> None:
    st.subheader(r.caption)
    st.write(r.detailed_description)
    c1, c2 = st.columns(2)
    c1.markdown("**Key objects**\n\n" + "\n".join(f"- {o}" for o in r.key_objects))
    c2.markdown("**Text in image**\n\n" + ("\n".join(f"- `{t}`" for t in r.text_in_image) or "_none_"))
    st.markdown(" ".join(f"`#{t}`" for t in r.tags))


def render_driving(r: DrivingSceneAnalysis) -> None:
    m1, m2, m3 = st.columns(3)
    m1.metric("Overall risk", SEVERITY_BADGE[r.overall_risk])
    m2.metric("Traffic light", r.traffic_light_state.replace("_", " "))
    m3.metric("Confidence", f"{r.confidence:.0%}")
    st.success(f"**Recommended action:** {r.recommended_action}")
    st.write(r.scene_summary)

    env = r.environment
    st.markdown(
        f"**Environment:** {env.weather} · {env.lighting} · {env.road_type} · road {env.road_condition}"
    )
    if r.hazards:
        st.markdown("#### Hazards")
        for h in sorted(r.hazards, key=lambda h: ["critical", "high", "medium", "low"].index(h.severity)):
            st.markdown(f"- {SEVERITY_BADGE[h.severity]} **{h.description}**: {h.reasoning}")
    if r.objects:
        st.markdown("#### Detected objects")
        st.dataframe([o.model_dump() for o in r.objects], use_container_width=True, hide_index=True)
    if r.traffic_signs:
        st.markdown("**Traffic signs:** " + "; ".join(r.traffic_signs))


def speak_button(text: str) -> None:
    """Read text aloud with the browser's built-in speech synthesis (free, no API)."""
    components.html(
        f"""<button onclick='speechSynthesis.cancel();
            speechSynthesis.speak(new SpeechSynthesisUtterance({json.dumps(text)}))'
            style="padding:6px 14px;border-radius:8px;border:1px solid #4F8BF9;background:#4F8BF9;
                   color:white;cursor:pointer;font-family:sans-serif">🔊 Speak</button>""",
        height=45,
    )


def render_detections(r: ObjectDetections, annotated_png: bytes) -> None:
    st.image(annotated_png, use_container_width=True)
    counts: dict[str, int] = {}
    for o in r.objects:
        counts[o.label] = counts.get(o.label, 0) + 1
    st.markdown(f"**{len(r.objects)} objects:** " + ", ".join(f"{k} ×{v}" for k, v in counts.items()))
    st.download_button("⬇️ Download annotated image", annotated_png, "detections.png", "image/png")


def render_cabin(r: CabinAnalysis) -> None:
    st.info(f"🔊 **Assistant says:** {r.assistant_message}")
    speak_button(r.assistant_message)
    m1, m2 = st.columns(2)
    m1.metric("Driver state", r.driver_state.replace("_", " "))
    m2.metric("Occupants", r.occupant_count)
    st.write(r.summary)
    if r.driver_observations:
        st.markdown("**Driver cues:**\n" + "\n".join(f"- {o}" for o in r.driver_observations))
    if r.dashboard_indicators:
        st.markdown("#### Dashboard indicators")
        for d in r.dashboard_indicators:
            with st.expander(f"{URGENCY_BADGE[d.urgency]} · {d.name} ({d.color})"):
                st.write(d.meaning)
                st.markdown(f"**What to do:** {d.suggested_action}")
    if r.safety_concerns:
        st.warning("**Safety concerns:**\n" + "\n".join(f"- {c}" for c in r.safety_concerns))


def render_reasoning(r: ReasoningAnswer) -> None:
    st.subheader(r.answer)
    st.progress(min(max(r.confidence, 0.0), 1.0), text=f"Confidence {r.confidence:.0%}")
    c1, c2 = st.columns(2)
    c1.markdown("**Observations**\n" + "\n".join(f"- {o}" for o in r.observations))
    c2.markdown("**Reasoning**\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(r.reasoning_steps, 1)))
    if r.uncertainties:
        st.caption("Uncertain: " + "; ".join(r.uncertainties))


# --------------------------------------------------------------------------- #
# Tabs
# --------------------------------------------------------------------------- #
with col_out:
    t_desc, t_chat, t_drive, t_detect, t_cabin, t_reason = st.tabs(
        ["📝 Describe", "💬 Visual Q&A", "🛣️ Driving scene", "🎯 Detect", "🧑‍✈️ In-cabin", "🧠 Reasoning"]
    )

    with t_desc:
        if st.button("Describe image", type="primary"):
            res, secs = run(lambda a, img: a.describe(img), image_bytes)
            if res:
                render_description(res)
                st.caption(f"{secs:.1f}s")
                json_download(res, "description")

    with t_chat:
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        if st.button("Clear chat"):
            st.session_state.chat_history = []
            st.rerun()

    with t_drive:
        st.caption("Exterior camera / dashcam frame → objects, hazards, risk level, recommended action.")
        if st.button("Analyse driving scene", type="primary"):
            res, secs = run(lambda a, img: a.analyze_driving_scene(img), image_bytes)
            if res:
                render_driving(res)
                st.caption(f"{secs:.1f}s")
                json_download(res, "driving_scene")

    with t_detect:
        st.caption("Bounding boxes for vehicles, pedestrians, signs and lights, drawn on the image.")
        if st.button("Detect objects", type="primary"):
            res, secs = run(lambda a, img: (a.detect_objects(img), a), image_bytes)
            if res:
                detections, assistant = res
                render_detections(detections, assistant.annotate(image_bytes, detections))
                st.caption(f"{secs:.1f}s")
                json_download(detections, "detections")

    with t_cabin:
        st.caption("Cabin or instrument-cluster photo → driver cues, warning lights, assistant message.")
        if st.button("Analyse cabin", type="primary"):
            res, secs = run(lambda a, img: a.analyze_cabin(img), image_bytes)
            if res:
                render_cabin(res)
                st.caption(f"{secs:.1f}s")
                json_download(res, "cabin")

    with t_reason:
        st.caption("Ask a question; the model lists observations and reasoning steps before answering.")
        question = st.text_input(
            "Question", placeholder="Is it safe to turn right here? / Which warning light is most urgent?"
        )
        if st.button("Reason", type="primary", disabled=not question):
            res, secs = run(lambda a, img, q: a.reason(img, q), image_bytes, question)
            if res:
                render_reasoning(res)
                st.caption(f"{secs:.1f}s")
                json_download(res, "reasoning")


# st.chat_input must live at the top level of the page.
if prompt := st.chat_input("Ask anything about the image (Visual Q&A tab)"):
    history = st.session_state.chat_history
    history.append({"role": "user", "content": prompt})

    def _ask(assistant: VisionAssistant, img: bytes) -> str:
        # Restore previous turns so the model keeps conversational context.
        prior = [(m["role"], m["content"]) for m in history[:-1]]
        return assistant.chat(img, history=prior).send(prompt)

    reply, _ = run(_ask, image_bytes)
    if reply:
        history.append({"role": "assistant", "content": reply})
    else:
        history.pop()
    st.rerun()
