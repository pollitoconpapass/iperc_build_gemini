"""Orquestación del análisis, independiente de Streamlit (testeable y reutilizable)."""
from pathlib import Path
from typing import Callable

from app.rag import retriever
from app.services import (
    annotation_service,
    excel_service,
    gemini_service,
    iperc_service,
    safety_talk_service,
    vision_service,
)


def run_analysis(scene: dict, media: list[Path], on_step: Callable[[str], None] | None = None) -> dict:
    notify = on_step or (lambda message: None)
    warnings: list[str] = []

    notify("Analizando el material con Gemini…")
    report = vision_service.analyze(scene, media)
    if not report.detected_hazards:
        raise iperc_service.IpercError(
            "No se identificaron peligros visibles. Prueba con mejor iluminación o un video más cercano."
        )

    notify(f"Identificados {len(report.detected_hazards)} peligros. Consultando el MTPE…")
    stats = iperc_service.collect_statistics(scene, report.detected_hazards)

    notify("Recuperando normativa…")
    try:
        refs = retriever.references_for(report.detected_hazards)
    except (retriever.RetrieverUnavailable, gemini_service.GeminiError) as exc:
        refs = {}
        warnings.append(str(exc))

    notify("Construyendo la matriz IPERC…")
    matrix = iperc_service.build_matrix(scene, report, stats, refs)

    # Marcas de color sobre la foto o el fotograma: sin llamadas extra a Gemini, y si fallan no frenan el análisis.
    try:
        annotated = annotation_service.annotate(report, matrix, media)
    except (OSError, ValueError) as exc:
        annotated = []
        warnings.append(f"No se pudieron marcar los peligros en la imagen: {exc}")

    notify("Preparando la charla de seguridad…")
    talk = safety_talk_service.generate(matrix, scene)

    notify("Generando el Excel…")
    return {
        "report": report,
        "stats": stats,
        "refs": refs,
        "matrix": matrix,
        "talk": talk,
        "excel": excel_service.build_workbook(matrix),
        "annotated": annotated,
        "warnings": warnings,
    }
