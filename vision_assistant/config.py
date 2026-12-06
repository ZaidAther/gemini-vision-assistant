"""Runtime configuration loaded from environment variables / a .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _normalize_host(host: str) -> str:
    """Ollama's own OLLAMA_HOST is often given without a scheme (e.g. 127.0.0.1:11434)."""
    host = host.strip().rstrip("/")
    if not host.startswith(("http://", "https://")):
        host = f"http://{host}"
    return host


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str | None
    gemini_model: str
    ollama_host: str
    ollama_model: str
    temperature: float
    max_image_side: int

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            gemini_api_key=os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            ollama_host=_normalize_host(os.getenv("OLLAMA_HOST", "http://localhost:11434")),
            ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2-vision"),
            temperature=float(os.getenv("TEMPERATURE", "0.2")),
            max_image_side=int(os.getenv("MAX_IMAGE_SIDE", "1600")),
        )
