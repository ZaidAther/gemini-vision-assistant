"""Command-line interface.

Examples:
    python cli.py describe samples/street.jpg
    python cli.py ask samples/street.jpg "How many cars are there?"
    python cli.py scene samples/dashcam.jpg
    python cli.py cabin samples/dashboard.jpg
    python cli.py reason samples/dashcam.jpg "Is it safe to change lanes left?"
    python cli.py chat samples/street.jpg
    python cli.py detect samples/dashcam.jpg -o boxes.png
    python cli.py eval eval/labels.json
    python cli.py scene samples/dashcam.jpg --provider ollama
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vision_assistant import PROVIDERS, ProviderError, Settings, VisionAssistant, create_provider
from vision_assistant.evaluation import evaluate


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Multimodal vision assistant (Gemini / Ollama).")
    p.add_argument("--provider", choices=PROVIDERS, default="gemini")
    p.add_argument("--model", help="Override the model name.")
    sub = p.add_subparsers(dest="command", required=True)

    for name, help_text in [
        ("describe", "Structured image description"),
        ("scene", "Driving-scene perception (JSON)"),
        ("cabin", "In-cabin / dashboard analysis (JSON)"),
        ("chat", "Interactive multi-turn Q&A about one image"),
    ]:
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument("image")

    sp = sub.add_parser("detect", help="Object detection with bounding boxes")
    sp.add_argument("image")
    sp.add_argument("-o", "--output", default="detections.png", help="Where to save the annotated image.")

    sp = sub.add_parser("eval", help="Evaluate driving-scene perception on a labelled image set")
    sp.add_argument("labels", help="Path to a labels JSON file (see eval/labels.example.json).")
    sp.add_argument("-o", "--output", default="eval/results.json", help="Where to save detailed results.")
    sp.add_argument("--delay", type=float, default=4.0, help="Seconds between requests (free-tier rate limits).")

    for name, help_text in [("ask", "Free-form visual question"), ("reason", "Step-by-step grounded answer")]:
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument("image")
        sp.add_argument("question")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    settings = Settings.from_env()
    try:
        assistant = VisionAssistant(
            create_provider(args.provider, settings, args.model),
            temperature=settings.temperature,
            max_image_side=settings.max_image_side,
        )
        if args.command == "describe":
            print(assistant.describe(args.image).model_dump_json(indent=2))
        elif args.command == "scene":
            print(assistant.analyze_driving_scene(args.image).model_dump_json(indent=2))
        elif args.command == "cabin":
            print(assistant.analyze_cabin(args.image).model_dump_json(indent=2))
        elif args.command == "reason":
            print(assistant.reason(args.image, args.question).model_dump_json(indent=2))
        elif args.command == "detect":
            detections = assistant.detect_objects(args.image)
            Path(args.output).write_bytes(assistant.annotate(args.image, detections))
            print(detections.model_dump_json(indent=2))
            print(f"Annotated image saved to {args.output}", file=sys.stderr)
        elif args.command == "eval":
            report = evaluate(assistant, args.labels, delay=args.delay)
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            Path(args.output).write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")
            print(report.to_markdown())
            print(f"\nDetailed results saved to {args.output}", file=sys.stderr)
        elif args.command == "ask":
            print(assistant.ask(args.image, args.question))
        elif args.command == "chat":
            chat = assistant.chat(args.image)
            print("Ask questions about the image. Empty line or Ctrl+C to quit.")
            while True:
                question = input("\nyou> ").strip()
                if not question:
                    break
                print(f"\nassistant> {chat.send(question)}")
    except ProviderError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print()
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
