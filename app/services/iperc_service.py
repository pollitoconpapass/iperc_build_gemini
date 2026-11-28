"""Construcción de la propuesta de matriz IPERC.

Metodología en docs/IPERC_METHODOLOGY.md. El nivel de riesgo SIEMPRE se recalcula aquí:
lo que proponga el modelo se valida contra la matriz, nunca se copia a ciegas.
"""
from datetime import datetime, timezone

from app.schemas.hazard import Hazard, HazardReport
from app.schemas.iperc import (
    Control,
    IpercDraft,
    IpercHazard,
    IpercMatrix,
    LegalReference,
    Project,
    RiskAssessment,
)
from app.schemas.statistics import StatisticsResult
from app.tools import mtpe_tools
from app.services import gemini_service

LEVEL_MATRIX: dict[tuple[str, str], str] = {
    ("Baja", "Ligeramente dañino"): "Trivial",
    ("Baja", "Dañino"): "Tolerable",
    ("Baja", "Extremadamente dañino"): "Moderado",
    ("Media", "Ligeramente dañino"): "Tolerable",
    ("Media", "Dañino"): "Moderado",
    ("Media", "Extremadamente dañino"): "Importante",
    ("Alta", "Ligeramente dañino"): "Moderado",
    ("Alta", "Dañino"): "Importante",
    ("Alta", "Extremadamente dañino"): "Intolerable",
}

PROMPT = """Eres especialista en Seguridad y Salud en el Trabajo del Perú. Propón una matriz IPERC
PRELIMINAR para los peligros visuales listados. Devuelve un elemento por cada `id` recibido.

Metodología obligatoria (matriz 3x3):
- Probabilidad: Baja / Media / Alta. Evalúa frecuencia y tiempo de exposición, no estadísticas históricas.
- Severidad: Ligeramente dañino / Dañino / Extremadamente dañino.
- NUNCA uses las estadísticas del MTPE como probabilidad: son contexto agregado de accidentes mortales.
- Si no puedes justificar probabilidad o severidad con la evidencia disponible, deja el campo en null.
- `justification` explica en una frase por qué asignaste esos valores.

Controles: ordena de mayor a menor jerarquía (Eliminación, Sustitución, Ingeniería, Administrativo, EPP).
Incluye al menos un control que NO sea EPP. Describe acciones concretas para este establecimiento.
Riesgo residual: solo si los controles propuestos lo justifican; si no, deja null.

No inventes artículos, leyes ni números normativos. No identifiques personas. No afirmes cumplimiento
normativo por apariencia. Responde en español.
"""


class IpercError(RuntimeError):
    pass


def level_for(probability: str | None, severity: str | None) -> str | None:
    if not probability or not severity:
        return None
    return LEVEL_MATRIX.get((probability, severity))


def _assess(assessment: RiskAssessment) -> RiskAssessment:
    return RiskAssessment(
        probability=assessment.probability,
        severity=assessment.severity,
        level=level_for(assessment.probability, assessment.severity),
        justification=assessment.justification,
    )


def collect_statistics(scene: dict, hazards: list[Hazard]) -> dict[str, StatisticsResult]:
    return {
        hazard.id: StatisticsResult.model_validate(
            mtpe_tools.execute_tool(
                "get_hazard_context",
                {"category": hazard.hazard_category, "activity": scene.get("activity"), "region": scene.get("region")},
            )
        )
        for hazard in hazards
    }


def activity_context(scene: dict) -> StatisticsResult | None:
    """Referencia general de la actividad, sin atribuirla al peligro."""
    if not scene.get("activity"):
        return None
    try:
        result = StatisticsResult.model_validate(
            mtpe_tools.execute_tool(
                "get_activity_statistics",
                {"activity": scene["activity"], "region": scene.get("region")},
            )
        )
    except (ValueError, FileNotFoundError):
        return None
    return result if result.available else None


def _context(report: HazardReport, stats: dict[str, StatisticsResult],
             refs: dict[str, list[LegalReference]]) -> str:
    blocks = []
    for hazard in report.detected_hazards:
        stat = stats.get(hazard.id)
        legal = refs.get(hazard.id, [])
        blocks.append(
            f"- id: {hazard.id}\n"
            f"  peligro: {hazard.name}\n"
            f"  categoría: {hazard.hazard_category}\n"
            f"  descripción: {hazard.description}\n"
            f"  evidencia visual: {hazard.visual_evidence}\n"
            f"  ubicación: {hazard.location_in_scene or 'no indicada'}\n"
            f"  consecuencias potenciales: {', '.join(hazard.potential_consequences) or 'no indicadas'}\n"
            f"  confianza visual: {hazard.confidence:.2f}\n"
            f"  MTPE: {stat.records if stat else 0} notificaciones de accidentes mortales equivalentes "
            f"({stat.period if stat else 'sin datos'})\n"
            f"  normativa recuperada: "
            + ("; ".join(f"{r.document} {r.article}" for r in legal) or "sin coincidencias relevantes")
        )
    return "\n".join(blocks)


def build_matrix(scene: dict, report: HazardReport, stats: dict[str, StatisticsResult],
                 refs: dict[str, list[LegalReference]]) -> IpercMatrix:
    if not report.detected_hazards:
        raise IpercError("No hay peligros identificados para construir la matriz.")

    prompt = (
        f"{PROMPT}\nEstablecimiento: actividad {scene.get('activity')}, región {scene.get('region')}.\n\n"
        f"Peligros:\n{_context(report, stats, refs)}"
    )
    data = gemini_service.generate_json(prompt, IpercDraft)
    draft = IpercDraft.model_validate(data)
    drafts = {item.id: item for item in draft.hazards}
    needs_context = any(not stats.get(h.id) or not stats[h.id].available for h in report.detected_hazards)
    context = activity_context(scene) if needs_context else None

    hazards: list[IpercHazard] = []
    for hazard in report.detected_hazards:
        item = drafts.get(hazard.id)
        observations: list[str] = []

        if item is None:
            observations.append("El modelo no devolvió propuesta para este peligro: requiere revisión manual.")
            item_activity, task, risk = "Por definir", "Por definir", hazard.name
            consequences, controls = hazard.potential_consequences, []
            initial, residual = RiskAssessment(), RiskAssessment()
        else:
            item_activity, task, risk = item.activity, item.task, item.risk
            consequences = item.consequences or hazard.potential_consequences
            controls = item.controls
            if item.initial_risk.level and item.initial_risk.level != level_for(
                item.initial_risk.probability, item.initial_risk.severity
            ):
                observations.append("El modelo propuso un nivel de riesgo inicial inconsistente con la matriz; se recalculó.")
            initial, residual = _assess(item.initial_risk), _assess(item.residual_risk)

        if not item or not item.has_non_epp_control:
            observations.append("Predominan o solo existen controles de EPP: la jerarquía de controles es insuficiente.")
        if initial.level is None:
            observations.append("Riesgo inicial pendiente de validación: falta justificar probabilidad o severidad.")
        if hazard.confidence < 0.5:
            observations.append("Evidencia visual de baja confianza: verificar en campo.")
        legal = refs.get(hazard.id, [])
        if not legal:
            observations.append("Sin referencia normativa recuperada para este peligro.")
        stat = stats.get(hazard.id)
        if stat is None or not stat.available:
            observations.append("Sin estadística MTPE equivalente para este tipo de peligro.")

        hazards.append(IpercHazard(
            id=hazard.id,
            activity=item_activity,
            task=task,
            hazard=hazard.name,
            category=hazard.hazard_category,
            risk=risk,
            consequences=consequences,
            visual_evidence=hazard.visual_evidence,
            confidence=hazard.confidence,
            initial_risk=initial,
            controls=[Control(**c.model_dump()) for c in controls],
            residual_risk=residual,
            legal_references=legal,
            mtpe_statistics=stat,
            mtpe_context=context if stat is None or not stat.available else None,
            requires_review=True,
            observations=observations,
        ))

    return IpercMatrix(
        project=Project(
            activity=scene.get("activity", ""),
            region=scene.get("region", ""),
            generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        ),
        hazards=hazards,
    )
