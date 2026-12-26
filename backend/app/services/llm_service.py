import json
import logging
from typing import Any, Mapping, Type, TypeVar

from pydantic import BaseModel, ValidationError
from app.config import get_settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

PLACEHOLDER_KEYS = {"", "your-gemini-api-key", "change-me-in-production", "your-api-key"}
PREFERRED_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.1-pro-preview",
    "gemini-flash-latest",
    "gemini-2.5-flash",
)
_resolved_model: str | None = None


class GeminiUnavailableError(RuntimeError):
    """Raised when Gemini is not configured or rejects a request."""


def is_gemini_configured() -> bool:
    """Accept any non-placeholder key; Gemini itself validates the format at call time."""
    key = get_settings().gemini_api_key.strip().lower()
    return key not in PLACEHOLDER_KEYS


def configure_genai():
    if not is_gemini_configured():
        raise GeminiUnavailableError("GEMINI_API_KEY is missing or is still a placeholder")
    import google.generativeai as genai

    genai.configure(api_key=get_settings().gemini_api_key.strip())
    return genai


def _candidate_models(genai, configured: str) -> list[str]:
    """Build an ordered candidate list from the configured model and available models."""
    try:
        available = [
            m.name.removeprefix("models/")
            for m in genai.list_models()
            if "generateContent" in getattr(m, "supported_generation_methods", [])
        ]
    except Exception as e:
        logger.warning("Could not list Gemini models: %s", e)
        return [configured, *PREFERRED_MODELS]

    if not available:
        return [configured, *PREFERRED_MODELS]

    ordered = [configured] if configured in available else []
    if configured not in available:
        logger.warning("Configured Gemini model '%s' is unavailable for this key; choosing a supported model", configured)
    ordered.extend(m for m in PREFERRED_MODELS if m in available and m not in ordered)
    ordered.extend(
        m for m in available if m.startswith("gemini-") and "image" not in m and m not in ordered
    )
    return ordered[:8]


def _generate_with_model(genai, model_name: str, contents: list[Any], generation_config: dict[str, Any]) -> str:
    model = genai.GenerativeModel(model_name=model_name)
    response = model.generate_content(contents, generation_config=generation_config)
    return getattr(response, "text", None) or ""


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

    global _resolved_model
    candidates = ([_resolved_model] if _resolved_model else []) + _candidate_models(genai, settings.gemini_model)
    last_error: Exception | None = None

    for model_name in dict.fromkeys(candidates):
        try:
            raw_text = _generate_with_model(genai, model_name, contents, generation_config)
            if not raw_text.strip():
                raise GeminiUnavailableError("Gemini returned an empty response")
            cleaned = raw_text.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("```")[1].removeprefix("json").strip()
            result = response_model.model_validate(json.loads(cleaned))
            if model_name != settings.gemini_model:
                logger.warning("Used fallback Gemini model %s (configured: %s)", model_name, settings.gemini_model)
            _resolved_model = model_name
            return result
        except (ValidationError, json.JSONDecodeError) as e:
            logger.error("Gemini structured output validation failed on %s: %s", model_name, e)
            raise GeminiUnavailableError(f"Invalid structured response from Gemini: {e}") from e
        except GeminiUnavailableError:
            raise
        except Exception as e:
            last_error = e
            is_model_error = (
                "not found" in str(e).lower()
                or "no longer available" in str(e).lower()
                or "not supported" in str(e).lower()
            )
            if is_model_error:
                logger.warning("Gemini model %s unavailable: %s", model_name, e)
                continue
            logger.exception("Gemini request failed on %s: %s", model_name, e)
            raise GeminiUnavailableError(f"Gemini request failed: {e}") from e

    raise GeminiUnavailableError(f"No usable Gemini model found: {last_error}")
