import json
import logging
from typing import Any, Mapping, Type, TypeVar

from pydantic import BaseModel, ValidationError
from app.config import get_settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

PLACEHOLDER_KEYS = {"", "your-gemini-api-key", "change-me-in-production", "your-api-key"}


class GeminiUnavailableError(RuntimeError):
    """Raised when Gemini is not configured or rejects a request."""


def is_gemini_configured() -> bool:
    key = get_settings().gemini_api_key.strip()
    return key not in PLACEHOLDER_KEYS and key.startswith("AIza")


def configure_genai():
    if not is_gemini_configured():
        raise GeminiUnavailableError("GEMINI_API_KEY is missing or is still a placeholder")
    import google.generativeai as genai

    genai.configure(api_key=get_settings().gemini_api_key.strip())
    return genai


def generate_structured(
    prompt: str,
    response_schema: Mapping[str, Any],
    response_model: Type[T],
    parts: list[dict[str, Any]] | None = None,
    temperature: float = 0.2,
) -> T:
    """Call Gemini in JSON mode with a response schema, then validate with Pydantic."""
    genai = configure_genai()
    settings = get_settings()
    contents: list[Any] = [prompt]
    if parts:
        contents.extend(parts)

    generation_config = {
        "response_mime_type": "application/json",
        "response_schema": dict(response_schema),
        "temperature": temperature,
    }

    try:
        model = genai.GenerativeModel(model_name=settings.gemini_model)
        response = model.generate_content(contents, generation_config=generation_config)
        raw_text = getattr(response, "text", None) or ""
        if not raw_text.strip():
            raise GeminiUnavailableError("Gemini returned an empty response")
        cleaned = raw_text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("```")[1].removeprefix("json").strip()
        data = json.loads(cleaned)
        return response_model.model_validate(data)
    except (ValidationError, json.JSONDecodeError) as e:
        logger.error("Gemini structured output validation failed: %s", e)
        raise GeminiUnavailableError(f"Invalid structured response from Gemini: {e}") from e
    except GeminiUnavailableError:
        raise
    except Exception as e:
        logger.exception("Gemini request failed: %s", e)
        raise GeminiUnavailableError(f"Gemini request failed: {e}") from e
