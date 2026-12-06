"""Streamlit UI for the multimodal vision assistant.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import io
import time
from pathlib import Path

import streamlit as st
from PIL import Image

import ui
from vision_assistant import PROVIDERS, ProviderError, Settings, VisionAssistant, create_provider, load_image

st.set_page_config(
    page_title="VisionAI · Perception Console", page_icon="🛰️", layout="wide", initial_sidebar_state="expanded"
)
ui.inject_theme()
settings = Settings.from_env()
SAMPLE_DIR = Path(__file__).parent / "samples"


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    ui.sidebar_brand()
    provider_name = st.selectbox(
        "Provider", PROVIDERS, format_func=lambda p: {"gemini": "Gemini · cloud", "ollama": "Ollama · local Llama"}[p]
    )
    default_model = settings.gemini_model if provider_name == "gemini" else settings.ollama_model
    model = st.text_input("Model", value=default_model)
    temperature = st.slider("Temperature", 0.0, 1.0, settings.temperature, 0.05)
    ready = provider_name == "ollama" or bool(settings.gemini_api_key)
    ui.status_card(provider_name, model, ready)
    if not ready:
        st.caption("Add `GEMINI_API_KEY` to `.env`. Free key: https://aistudio.google.com/apikey")
    st.caption("⚠️ Portfolio demo, not a certified safety system. Never rely on it for real driving decisions.")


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
        with st.spinner(f"Running perception on {model} …"):
            result = fn(assistant, *args)
        return result, time.perf_counter() - start
    except ProviderError as exc:
        st.error(str(exc))
    except Exception as exc:  # surface unexpected errors instead of a blank page
        st.exception(exc)
    return None, 0.0


def meta(secs: float, result, name: str) -> None:
    c1, c2 = st.columns([3, 1])
    c1.caption(f"⏱ {secs:.1f}s · {provider_name} › {model}")
    c2.download_button("⬇ JSON", result.model_dump_json(indent=2), f"{name}.json", "application/json",
                       width="stretch", key=f"dl-{name}")


# --------------------------------------------------------------------------- #
# Hero + input
# --------------------------------------------------------------------------- #
ui.hero(model)
st.write("")

col_in, col_out = st.columns([5, 7], gap="large")

with col_in:
    ui.section("01", "Input feed", "Upload a frame or capture one with your camera")
    source = st.segmented_control(
        "Image source", ["📁 Upload", "📷 Camera"], default="📁 Upload", label_visibility="collapsed"
    )
    file = (
        st.camera_input("Take a photo", label_visibility="collapsed")
        if source == "📷 Camera"
        else st.file_uploader("Image", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
    )

SAMPLES = {
    "🌪️ Hazard": "hazard.jpg",
    "🛣️ Dashcam": "dashcam.jpg",
    "🛑 Stop sign": "street.jpg",
    "💡 Dashboard": "dashboard.jpg",
}
available = {k: v for k, v in SAMPLES.items() if (SAMPLE_DIR / v).exists()}

image_bytes: bytes | None = file.getvalue() if file is not None else None
if image_bytes is None and available:
    with col_in:
        pick = st.pills("Or try a sample", list(available), key="sample")
    if pick:
        image_bytes = (SAMPLE_DIR / available[pick]).read_bytes()

if image_bytes is None:
    with col_in:
        ui.hud_empty()
    with col_out:
        ui.section("02", "Capabilities", "Six perception workflows, one image")
        ui.features()
    ui.footer()
    st.stop()

preview = load_image(image_bytes, max_side=1280)
width, height = Image.open(io.BytesIO(preview.data)).size

# New image → clear previous results and chat.
if st.session_state.get("image_key") != preview.digest:
    st.session_state.image_key = preview.digest
    st.session_state.chat_history = []
    st.session_state.results = {}
results: dict = st.session_state.results

with col_in:
    detect_result = results.get("detect")
    if detect_result:
        ui.hud_image(detect_result[2], "image/png", "CAM_FRONT · DETECTIONS", "● AI", f"{width}×{height}")
    else:
        ui.hud_image(
            preview.data, preview.mime_type, "CAM_FRONT · LIVE", "● REC", f"{width}×{height} · #{preview.digest[:8]}"
        )


# --------------------------------------------------------------------------- #
# Workflows
# --------------------------------------------------------------------------- #
with col_out:
    ui.section("02", "Analysis", "Pick a workflow and run it on the current frame")
    t_drive, t_detect, t_cabin, t_reason, t_desc, t_chat = st.tabs(
        ["🛣️ Driving scene", "🎯 Detect", "🧑‍✈️ In-cabin", "🧠 Reasoning", "📝 Describe", "💬 Visual Q&A"]
    )

    with t_drive:
        if st.button("Run driving-scene perception", type="primary", width="stretch"):
            res, secs = run(lambda a, img: a.analyze_driving_scene(img), image_bytes)
            if res:
                results["drive"] = (res, secs)
        if "drive" in results:
            res, secs = results["drive"]
            ui.driving(res)
            meta(secs, res, "driving_scene")
        else:
            st.caption("Dashcam or road photo → objects, hazards, risk gauge and a recommended action.")

    with t_detect:
        if st.button("Detect objects", type="primary", width="stretch"):
            res, secs = run(lambda a, img: (a.detect_objects(img), a), image_bytes)
            if res:
                detections, assistant = res
                results["detect"] = (detections, secs, assistant.annotate(image_bytes, detections))
                st.rerun()  # redraw the HUD with the annotated frame
        if "detect" in results:
            res, secs, png = results["detect"]
            ui.detections(res)
            st.caption("Boxes are drawn on the input feed on the left.")
            meta(secs, res, "detections")
            st.download_button("⬇ Annotated image", png, "detections.png", "image/png", key="dl-png")
        else:
            st.caption("Labelled bounding boxes for vehicles, pedestrians, signs and lights.")

    with t_cabin:
        if st.button("Analyse cabin / dashboard", type="primary", width="stretch"):
            res, secs = run(lambda a, img: a.analyze_cabin(img), image_bytes)
            if res:
                results["cabin"] = (res, secs)
        if "cabin" in results:
            res, secs = results["cabin"]
            ui.cabin(res)
            meta(secs, res, "cabin")
        else:
            st.caption("Cabin or instrument-cluster photo → driver cues, warning lights and a spoken message.")

    with t_reason:
        question = st.text_input(
            "Question", placeholder="Is it safe to turn right here? · Which warning light is most urgent?",
            label_visibility="collapsed",
        )
        if st.button("Reason step by step", type="primary", width="stretch", disabled=not question):
            res, secs = run(lambda a, img, q: a.reason(img, q), image_bytes, question)
            if res:
                results["reason"] = (res, secs)
        if "reason" in results:
            res, secs = results["reason"]
            ui.reasoning(res)
            meta(secs, res, "reasoning")

    with t_desc:
        if st.button("Describe image", type="primary", width="stretch"):
            res, secs = run(lambda a, img: a.describe(img), image_bytes)
            if res:
                results["desc"] = (res, secs)
        if "desc" in results:
            res, secs = results["desc"]
            ui.description(res)
            meta(secs, res, "description")

    with t_chat:
        if not st.session_state.chat_history:
            st.caption("Ask anything about the image using the chat box at the bottom of the page.")
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🛰️"):
                st.markdown(msg["content"])
        if st.session_state.chat_history and st.button("Clear chat"):
            st.session_state.chat_history = []
            st.rerun()

ui.footer()

# st.chat_input must live at the top level of the page.
if prompt := st.chat_input("Ask anything about the image…"):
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
