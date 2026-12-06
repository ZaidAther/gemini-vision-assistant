"""Multimodal vision assistant powered by Gemini (with an optional local Llama backend)."""

from .assistant import StructuredOutputError, VisionAssistant, VisionChat, parse_model_json
from .config import Settings
from .images import ImageInput, load_image
from .providers import (
    PROVIDERS,
    GeminiProvider,
    Message,
    OllamaProvider,
    ProviderError,
    VisionProvider,
    create_provider,
)

__version__ = "1.0.0"

__all__ = [
    "PROVIDERS",
    "GeminiProvider",
    "ImageInput",
    "Message",
    "OllamaProvider",
    "ProviderError",
    "Settings",
    "StructuredOutputError",
    "VisionAssistant",
    "VisionChat",
    "VisionProvider",
    "create_provider",
    "load_image",
    "parse_model_json",
]
