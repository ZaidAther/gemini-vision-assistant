"""Model providers behind one interface.

`GeminiProvider` (default) calls Google's Gemini API through the official
`google-genai` SDK. `OllamaProvider` runs a local vision model such as
Llama 3.2 Vision for offline / privacy-sensitive use. Both take the same
messages and return raw text (JSON text when a schema is given).
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Literal

import requests
from pydantic import BaseModel

from .config import Settings
from .images import ImageInput


class ProviderError(RuntimeError):
    """Raised when a model call fails in a way the user should see."""


@dataclass
class Message:
    role: Literal["user", "assistant"]
    text: str
    images: list[ImageInput] = field(default_factory=list)


class VisionProvider(ABC):
    name: str = "base"
    model: str = ""

    @abstractmethod
    def generate(
        self,
        messages: list[Message],
        *,
        system: str | None = None,
        schema: type[BaseModel] | None = None,
        temperature: float = 0.2,
    ) -> str:
        """Return the model's text reply (JSON text when `schema` is given)."""


# --------------------------------------------------------------------------- #
# Gemini
# --------------------------------------------------------------------------- #
_TRANSIENT_CODES = {429, 500, 502, 503, 504}


class GeminiProvider(VisionProvider):
    name = "gemini"

    def __init__(self, api_key: str | None, model: str, max_retries: int = 3):
        if not api_key:
            raise ProviderError(
                "GEMINI_API_KEY is not set. Create a free key at "
                "https://aistudio.google.com/apikey and put it in your .env file."
            )
        from google import genai  # imported lazily so Ollama-only users don't need it

        self._client = genai.Client(api_key=api_key)
        self.model = model
        self.max_retries = max_retries

    def generate(self, messages, *, system=None, schema=None, temperature=0.2) -> str:
        from google.genai import types

        contents = []
        for m in messages:
            parts = [types.Part.from_bytes(data=img.data, mime_type=img.mime_type) for img in m.images]
            if m.text:
                parts.append(types.Part.from_text(text=m.text))
            contents.append(types.Content(role="user" if m.role == "user" else "model", parts=parts))

        config_kwargs: dict = {"system_instruction": system, "temperature": temperature}
        if schema is not None:
            config_kwargs["response_mime_type"] = "application/json"
            config_kwargs["response_schema"] = schema
        config = types.GenerateContentConfig(**config_kwargs)

        for attempt in range(self.max_retries + 1):
            try:
                response = self._client.models.generate_content(
                    model=self.model, contents=contents, config=config
                )
            except Exception as exc:  # SDK raises several error types
                code = getattr(exc, "code", None)
                if code in _TRANSIENT_CODES and attempt < self.max_retries:
                    time.sleep(2**attempt)
                    continue
                if code == 429:
                    raise ProviderError(
                        "Gemini rate limit reached (free tier). Wait a minute and try again."
                    ) from exc
                raise ProviderError(f"Gemini request failed: {exc}") from exc

            text = response.text
            if not text:
                raise ProviderError(
                    "Gemini returned an empty response (it may have been blocked by safety filters)."
                )
            return text

        raise ProviderError("Gemini request failed after retries.")  # pragma: no cover


# --------------------------------------------------------------------------- #
# Ollama (local Llama 3.2 Vision, LLaVA, Gemma 3, ...)
# --------------------------------------------------------------------------- #
class OllamaProvider(VisionProvider):
    name = "ollama"

    def __init__(self, host: str, model: str, timeout: int = 300):
        self.host = host.rstrip("/")
        self.model = model
        self.timeout = timeout

    def generate(self, messages, *, system=None, schema=None, temperature=0.2) -> str:
        payload_messages: list[dict] = []
        if system:
            payload_messages.append({"role": "system", "content": system})
        for m in messages:
            entry: dict = {"role": m.role, "content": m.text}
            if m.images:
                entry["images"] = [img.b64 for img in m.images]
            payload_messages.append(entry)

        payload: dict = {
            "model": self.model,
            "messages": payload_messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if schema is not None:
            payload["format"] = schema.model_json_schema()

        try:
            resp = requests.post(f"{self.host}/api/chat", json=payload, timeout=self.timeout)
            resp.raise_for_status()
        except requests.ConnectionError as exc:
            raise ProviderError(
                f"Could not reach Ollama at {self.host}. Start it with `ollama serve` and "
                f"pull the model with `ollama pull {self.model}`."
            ) from exc
        except requests.RequestException as exc:
            raise ProviderError(f"Ollama request failed: {exc}") from exc

        return resp.json()["message"]["content"]


# --------------------------------------------------------------------------- #
# Factory
# --------------------------------------------------------------------------- #
PROVIDERS = ("gemini", "ollama")


def create_provider(name: str, settings: Settings | None = None, model: str | None = None) -> VisionProvider:
    settings = settings or Settings.from_env()
    name = name.lower()
    if name == "gemini":
        return GeminiProvider(settings.gemini_api_key, model or settings.gemini_model)
    if name == "ollama":
        return OllamaProvider(settings.ollama_host, model or settings.ollama_model)
    raise ValueError(f"Unknown provider {name!r}. Choose from: {', '.join(PROVIDERS)}")
