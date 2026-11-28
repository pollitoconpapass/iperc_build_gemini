"""Recuperación normativa para cada peligro identificado."""
from app.config import settings
from app.rag import embeddings, vector_store
from app.schemas.hazard import CATEGORY_LABELS, Hazard
from app.schemas.iperc import LegalReference

MIN_SCORE = 0.5
MAX_REFERENCES = 3


class RetrieverUnavailable(RuntimeError):
    pass


def query_for(hazard: Hazard) -> str:
    consequence = ", ".join(hazard.potential_consequences[:3])
    return (
        f"Obligaciones del empleador sobre {hazard.name.lower()} "
        f"({CATEGORY_LABELS.get(hazard.hazard_category, hazard.hazard_category)}). "
        f"Consecuencias: {consequence or 'no especificadas'}. "
        "Prevención, controles, mantenimiento e inspección en seguridad y salud en el trabajo."
    )


def references_for(hazards: list[Hazard]) -> dict[str, list[LegalReference]]:
    if not settings.index_ready():
        raise RetrieverUnavailable(
            "El índice normativo no está generado. Ejecuta `python scripts/ingest_documents.py`."
        )
    if not hazards:
        return {}
    store = vector_store.get_store()
    queries = [query_for(hazard) for hazard in hazards]
    vectors = embeddings.embed(queries, task_type="RETRIEVAL_QUERY")
    result: dict[str, list[LegalReference]] = {}
    for hazard, vector in zip(hazards, vectors):
        result[hazard.id] = [
            LegalReference(
                document=chunk["document_name"],
                article=f"Artículo {chunk['article_number']}",
                content=chunk["content"],
                page=chunk.get("page_number"),
                source=chunk.get("source", ""),
                chunk_id=chunk["chunk_id"],
            )
            for chunk, score in store.search(vector, k=MAX_REFERENCES)
            if score >= MIN_SCORE
        ]
    return result
