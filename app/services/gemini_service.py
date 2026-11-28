"""Cliente único de Vertex AI (Gemini) con Application Default Credentials."""
import json
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.config import settings

MAX_INLINE_MB = 20


class GeminiError(RuntimeError):
    pass


_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client
    if not settings.vertex_project:
        raise GeminiError("GOOGLE_CLOUD_PROJECT no configurado en .env")
    if _client is None:
        _client = genai.Client(vertexai=True, project=settings.vertex_project, location=settings.vertex_location)
    return _client


def _media_parts(media: list[Path]) -> list[types.Part]:
    from app.services import video_service

    parts: list[types.Part] = []
    total = 0
    for path in media:
        data = path.read_bytes()
        total += len(data)
        parts.append(types.Part.from_bytes(data=data, mime_type=video_service.mime_for(path)))
    if total > MAX_INLINE_MB * 1024 * 1024:
        raise GeminiError(
            f"El material supera {MAX_INLINE_MB} MB. Recorta el video o usa menos fotografías."
        )
    return parts


def generate_json(prompt: str, schema: type[BaseModel], media: list[Path] | None = None,
                  model: str | None = None, temperature: float = 0.2) -> dict[str, Any]:
    client = get_client()
    try:
        contents: list[Any] = [*_media_parts(media or []), prompt]
        response = client.models.generate_content(
            model=model or settings.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(
                temperature=temperature,
                response_mime_type="application/json",
                response_schema=schema,
            ),
        )
        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, BaseModel):
            return parsed.model_dump()
        if isinstance(parsed, dict):
            return parsed
        try:
            return json.loads(response.text or "")
        except json.JSONDecodeError as exc:
            raise GeminiError("Gemini devolvió una respuesta que no es JSON válido.") from exc
    except GeminiError:
        raise
    except Exception as exc:
        raise GeminiError(f"Error al llamar a Vertex AI: {str(exc)}") from exc


def generate_text(prompt: str, model: str | None = None, temperature: float = 0.4) -> str:
    client = get_client()
    try:
        response = client.models.generate_content(
            model=model or settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=temperature),
        )
        return (response.text or "").strip()
    except Exception as exc:
        raise GeminiError(f"Error al llamar a Vertex AI: {str(exc)}") from exc
