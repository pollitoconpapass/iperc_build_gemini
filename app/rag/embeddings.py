"""Embeddings de Google. La dimensionalidad debe coincidir con el índice."""
import numpy as np
from google.genai import types

from app.config import settings
from app.services import gemini_service

BATCH_SIZE = 50


def embed(texts: list[str], task_type: str = "RETRIEVAL_DOCUMENT") -> np.ndarray:
    if not texts:
        return np.zeros((0, settings.embedding_dim), dtype=np.float32)
    client = gemini_service.get_client()
    vectors: list[list[float]] = []
    try:
        for start in range(0, len(texts), BATCH_SIZE):
            response = client.models.embed_content(
                model=settings.embedding_model,
                contents=texts[start:start + BATCH_SIZE],
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    output_dimensionality=settings.embedding_dim,
                ),
            )
            vectors.extend(item.values for item in response.embeddings)
    except Exception as exc:
        raise gemini_service.GeminiError(
            f"Error generando embeddings: {str(exc)}"
        ) from exc

    array = np.asarray(vectors, dtype=np.float32)
    if array.shape != (len(texts), settings.embedding_dim):
        raise gemini_service.GeminiError(
            f"Embeddings con forma inesperada {array.shape}; se esperaba ({len(texts)}, {settings.embedding_dim})."
        )
    norms = np.linalg.norm(array, axis=1, keepdims=True)
    return array / np.clip(norms, 1e-8, None)
