# 🚗 Multimodal Vision Assistant: Gemini Vision for Vehicle Perception & In-Cabin AI

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Gemini](https://img.shields.io/badge/Gemini-3.5%20Flash--Lite-8E75B2)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)
![License](https://img.shields.io/badge/license-MIT-green)

A multimodal AI application that uses **Google Gemini Vision** to interpret images and produce
context-aware natural-language descriptions, answers to visual questions, and **schema-validated
structured reasoning** for two automotive scenarios:

- **Vehicle perception**: a road or dashcam frame goes in. Out come detected objects, traffic signs and light state, ranked hazards, an overall risk level and a recommended driving action.
- **In-cabin assistant**: a cabin or dashboard photo goes in. Out come driver-attention cues, explanations of the warning lights, and a short spoken-style message for the driver.

> ⚠️ This is a portfolio and research demo, not a certified safety system. Don't use it to make real driving decisions.

![Demo: driving scene, detection, in-cabin and reasoning workflows](docs/demo.gif)
<sub>A tour of the perception console. Every result shown is real Gemini 3.5 Flash-Lite output on freely licensed photos.</sub>

<details>
<summary>Full-size screenshot</summary>

![VisionAI Perception Console](docs/screenshot.png)
</details>

![Object detection on a post-hurricane dashcam frame](docs/examples/detections_hazard.png)
<sub>Real output of the 🎯 Detect workflow on the same frame.</sub>

---

## ✨ Features

| Workflow | What it does | Output |
|---|---|---|
| 📝 **Describe** | Caption, detailed description, key objects, OCR of visible text, tags | `ImageDescription` JSON |
| 💬 **Visual Q&A** | Multi-turn chat about one image, with conversational memory | Natural language |
| 🎯 **Detect** | 2D object detection; labelled bounding boxes are drawn on the image | `ObjectDetections` JSON + annotated PNG |
| 🛣️ **Driving scene** | ADAS-style perception: objects, distances, hazards with severity and reasoning, risk level, recommended action | `DrivingSceneAnalysis` JSON |
| 🧑‍✈️ **In-cabin** | Driver state (attentive, distracted, drowsy), occupants, dashboard warning-light explanations with urgency, and a 🔊 **Speak** button that reads the message aloud | `CabinAnalysis` JSON |
| 🧠 **Reasoning** | Grounded step-by-step answer: observations, then reasoning steps, then answer, confidence and uncertainties | `ReasoningAnswer` JSON |

**Engineering highlights**

- **Structured outputs.** Pydantic schemas are passed to Gemini as `response_schema`, so the model must return valid, typed JSON. A tolerant parser recovers from code fences or extra prose.
- **Pluggable providers.** Gemini is the default (cloud). **Llama 3.2 Vision via Ollama** is an optional local backend for offline or privacy-sensitive in-cabin data. Both sit behind one `VisionProvider` interface.
- **Grounding prompts.** System prompts tell the model to report only what is visible, to state uncertainty, and never to identify people.
- **Image preprocessing.** EXIF rotation is fixed, images are converted to RGB, resized to a bounded size and re-encoded as JPEG. This means smaller payloads and faster responses on the free tier.
- **Resilience.** Automatic retry with exponential backoff on rate limits and 5xx errors, and clear error messages in the UI.
- **Measured, not guessed.** An evaluation tool scores risk accuracy, traffic-light accuracy and object recall against hand labels. It was used to find and fix a prompt weakness, then checked on a held-out set labelled in advance (see [Evaluation](#-evaluation)).
- **Tested offline.** Unit tests use a fake provider, so CI runs without an API key. GitHub Actions runs `ruff` and `pytest`.
- **Polished UI.** A custom design system in [`ui.py`](ui.py): animated 3D hero, glass panels, a HUD camera frame with a scanning line, 3D-tilt tiles, a risk gauge and one-click sample images. All model text is HTML-escaped before it is rendered.
- **Three ways to use it:** Streamlit web UI, a CLI, or as a Python library.

## 🏗️ Architecture

```mermaid
flowchart LR
    A[Image: upload / camera / file] --> B[Preprocess<br/>EXIF fix · resize · JPEG]
    B --> C[VisionAssistant<br/>workflow + prompt + schema]
    C --> D{VisionProvider}
    D -->|default| E[Gemini API<br/>google-genai SDK]
    D -->|optional, local| F[Ollama<br/>Llama 3.2 Vision]
    E --> G[JSON / text]
    F --> G
    G --> H[Pydantic validation]
    H --> I[Streamlit UI · CLI · Python API]
```

## 🚀 Quick start

### 1. Get a free Gemini API key
Go to <https://aistudio.google.com/apikey> and create a key. The free tier is enough for this project.

### 2. Install
```bash
git clone https://github.com/ZaidAther/gemini-vision-assistant.git
cd gemini-vision-assistant
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure
```bash
cp .env.example .env      # Windows: copy .env.example .env
# then open .env and paste your GEMINI_API_KEY
```

### 4. Run
```bash
streamlit run app.py
```
Open <http://localhost:8501>, upload an image and pick a tab. To get the free sample photos, run `python samples/download_samples.py` (credits are in [`samples/README.md`](samples/README.md)).

## 🖥️ CLI

```bash
python cli.py describe samples/street.jpg
python cli.py ask      samples/street.jpg "How many cars are parked?"
python cli.py scene    samples/dashcam.jpg
python cli.py cabin    samples/dashboard.jpg
python cli.py reason   samples/dashcam.jpg "Is it safe to change lanes to the left?"
python cli.py chat     samples/street.jpg            # interactive
python cli.py detect   samples/hazard.jpg -o boxes.png
python cli.py eval     eval/labels.json
python cli.py scene    samples/dashcam.jpg --provider ollama
```

## 🐍 Python API

```python
from vision_assistant import VisionAssistant, create_provider

assistant = VisionAssistant(create_provider("gemini"))

scene = assistant.analyze_driving_scene("samples/dashcam.jpg")
print(scene.overall_risk, "→", scene.recommended_action)
for h in scene.hazards:
    print(f"[{h.severity}] {h.description}: {h.reasoning}")

chat = assistant.chat("samples/dashboard.jpg")
print(chat.send("Which warning light is on?"))
print(chat.send("Can I keep driving?"))
```

<details>
<summary>Real <code>scene</code> output for <code>samples/hazard.jpg</code></summary>

```json
{
  "scene_summary": "The ego vehicle is approaching an intersection on a sunny day with clear skies. There is a green traffic light overhead and piles of debris or brush on the right roadside near a leaning pole.",
  "environment": {
    "weather": "clear",
    "lighting": "daylight",
    "road_type": "urban street",
    "road_condition": "dry"
  },
  "objects": [
    {
      "label": "traffic light",
      "category": "traffic_light",
      "position": "ahead, overhead",
      "distance": "medium",
      "relevance": "high"
    },
    {
      "label": "street sign Gornto Rd",
      "category": "traffic_sign",
      "position": "ahead, overhead",
      "distance": "medium",
      "relevance": "medium"
    },
    {
      "label": "debris pile",
      "category": "obstacle",
      "position": "right roadside",
      "distance": "medium",
      "relevance": "medium"
    },
    {
      "label": "leaning utility pole",
      "category": "obstacle",
      "position": "right roadside",
      "distance": "medium",
      "relevance": "medium"
    },
    {
      "label": "distant vehicle",
      "category": "vehicle",
      "position": "ego lane, ahead",
      "distance": "far",
      "relevance": "low"
    }
  ],
  "traffic_signs": [
    "Gornto Rd"
  ],
  "traffic_light_state": "green",
  "hazards": [
    {
      "description": "Debris pile on the right roadside",
      "severity": "medium",
      "reasoning": "Large pile of branches or yard waste is accumulated on the right shoulder and may spill into the roadway or obscure visibility."
    },
    {
      "description": "Leaning utility pole",
      "severity": "medium",
      "reasoning": "A pole near the debris on the right side appears misaligned or leaning, presenting potential structural hazard."
    }
  ],
  "overall_risk": "medium",
  "recommended_action": "Proceed with caution through the green light while monitoring the debris and leaning pole on the right side.",
  "confidence": 0.95
}
```
</details>

More real outputs are in [`docs/examples/`](docs/examples/): the in-cabin analysis of a door-open warning, grounded reasoning about a "no right turn" sign, and annotated detections.

## 📊 Evaluation

`python cli.py eval eval/labels.json` runs the driving-scene workflow on **18 hand-labelled photos**: clear days, rain, snow and whiteout, night, flooding, crash scenes, work zones, a school zone, cyclists, dense scooter traffic and storm debris. It scores the output against the labels. To download the photos, run `python samples/download_samples.py`.

I improved the perception prompt in two measured steps:

| Metric | v1: baseline prompt | v2: + hazard checklist | v3: + calibrated severity scale |
|---|---|---|---|
| Valid structured output | 100% | 100% | 100% |
| Risk-level accuracy (exact) | 61% | 61% | **72%** (both runs) |
| Risk within one level | 100% | 100% | 100% |
| Traffic-light accuracy | 100% | 100% | 100% |
| Object recall (must-detect items) | 89% | 96% | **93–96%** |
| Mean latency | 3.1 s | 3.5 s | 2.9–6.4 s |

**What I learned:**
- **v1** often *underrated* risk. It called a rainy highway, a night-time snowy road, a construction zone and a post-hurricane street with debris "low".
- **v2** added an explicit hazard checklist (debris, damaged infrastructure, road works, flooding and so on). Recall went up, but its blunt rule ("any of these means at least *medium*") made the model **anchor on medium**. It downgraded a whiteout and a flooded street, and over-escalated calm scenes.
- **v3** replaced that rule with a **defined severity scale** (what makes a scene low, medium, high or critical). Exact accuracy rose to 72%, and it was the same in two independent runs. Every prediction is within one level of the label.

**Honest caveats:**
- Risk labels are partly subjective. That's why "within one level" is reported too.
- The prompt was tuned on these 18 photos, so the table above is a tuning score. The held-out test below is the fairer number.
- The remaining errors are mostly borderline low-vs-medium calls.

### Held-out test

To check that v3 wasn't just fitted to the tuning photos, I collected **12 new photos** (tunnels, dense and light fog, rain on the windscreen, dusk, motorway jams, a roundabout, intersections, open highway). I wrote and committed their labels ([`eval/labels_holdout.json`](eval/labels_holdout.json)) *before* the first model run, ran the unchanged v3 prompt **once**, and changed nothing afterwards.

```bash
python cli.py eval eval/labels_holdout.json
```

| Metric | Held-out (12 photos, one run) |
|---|---|
| Valid structured output | 100% |
| Risk-level accuracy (exact) | **83%** (10/12) |
| Risk within one level | 100% |
| Object recall (must-detect items) | 92% |
| Mean latency | 2.8 s |

The two misses were both borderline low-vs-medium calls, one in each direction. Traffic through a rain-covered windscreen was rated low (label: medium). A calm highway seen through a windscreen was rated medium (label: low). Twelve photos is a small sample, so read 83% as "in the same range as the tuning score", not as an improvement on it.

Raw results: [`results_holdout.json`](eval/results_holdout.json), [`results_baseline.json`](eval/results_baseline.json), [`results_checklist.json`](eval/results_checklist.json), [`results_calibrated.json`](eval/results_calibrated.json), [`results_calibrated_run2.json`](eval/results_calibrated_run2.json).

## 🦙 Optional: run locally with Llama 3.2 Vision (no API key)

```bash
# install Ollama from https://ollama.com, then:
ollama pull llama3.2-vision       # ~8 GB; a GPU is strongly recommended
streamlit run app.py              # choose "Ollama (local Llama)" in the sidebar
```

**Gemini vs Llama in this project**

| | Gemini 3.5 Flash-Lite (default) | Llama 3.2 Vision 11B (optional) |
|---|---|---|
| Cost | Free tier (rate-limited) | Free, runs locally |
| Fine detail (small signs, dashboard icons, text) | Strong | Weaker |
| Structured JSON reliability | Native schema enforcement | Good, less consistent |
| Hardware | None | ~8 GB+ RAM/VRAM |
| Privacy | Images sent to Google | Fully on-device |

## 📁 Project structure

```
gemini-vision-assistant/
├── app.py                    # Streamlit app (layout + workflows)
├── ui.py                     # Design system: CSS + HTML components
├── cli.py                    # Command-line interface
├── vision_assistant/
│   ├── assistant.py          # Workflows, chat session, JSON parsing
│   ├── providers.py          # Gemini + Ollama providers, retry logic
│   ├── evaluation.py         # Metrics against labelled images
│   ├── schemas.py            # Pydantic structured-output schemas
│   ├── prompts.py            # System prompts and grounding rules
│   ├── images.py             # Image loading and preprocessing
│   └── config.py             # Environment settings
├── eval/                     # Labels and evaluation results
├── docs/examples/            # Real model outputs
├── samples/                  # Sample photo downloader and credits
├── tests/                    # Offline unit tests (fake provider)
├── .github/workflows/ci.yml  # Lint + tests on every push
├── Dockerfile
└── requirements.txt
```

## 🧪 Development

```bash
pip install -r requirements-dev.txt
ruff check .
pytest -q
```

## 🐳 Docker

```bash
docker build -t vision-assistant .
docker run -p 8501:8501 --env-file .env vision-assistant
```

## ☁️ Free deployment (Streamlit Community Cloud)

1. Push this repo to GitHub.
2. Go to <https://share.streamlit.io>, click **New app**, and choose your repo with `app.py` as the main file.
3. Under **Advanced settings → Secrets**, add `GEMINI_API_KEY = "your-key"`.
4. Deploy, then put the public URL at the top of this README.

## ⚠️ Limitations

- A single frame has no motion, speed or depth information, so distances are coarse estimates.
- Vision-language models can hallucinate. The grounding prompts and confidence scores reduce this but don't eliminate it.
- Driver-state estimates come from visible cues only. This is not a medical or fatigue assessment.
- The free tier has rate limits. Wait a minute if you see a rate-limit message.

## 🗺️ Roadmap

- [ ] Video and dashcam clip support (frame sampling plus temporal reasoning)
- [x] Bounding boxes using Gemini's object-detection output, drawn on the image
- [x] Voice output for the in-cabin assistant message (browser text-to-speech)
- [x] Evaluation tool with a labelled image set
- [x] 18-image evaluation set covering weather, night, flooding and work zones
- [x] 12-image held-out test set, labelled before the first run
- [ ] Held-out test split and a larger set (for example, frames from public driving datasets)

## 📄 License

MIT. See [LICENSE](LICENSE).
