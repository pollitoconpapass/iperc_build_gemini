"""Charla de seguridad de ~5 minutos basada en los peligros del establecimiento."""
from app.schemas.iperc import IpercMatrix
from app.services import gemini_service

MIN_WORDS = 400

PROMPT = """Redacta una charla de seguridad de cinco minutos (650–800 palabras) para los trabajadores
del establecimiento analizado. Español sencillo y directo. No es una explicación genérica: cada punto
debe referirse a los peligros y controles de la matriz adjunta.

Estructura exacta, con estos títulos markdown:
1. Título
2. Objetivo
3. Introducción
4. Peligros identificados
5. Consecuencias potenciales
6. Medidas preventivas
7. Recomendaciones prácticas
8. Pregunta para los trabajadores
9. Conclusión

Reglas:
- Nada de alarmismo ni de culpar a los trabajadores.
- No inventes leyes, artículos ni cifras. Si mencionas estadísticas, usa solo las de la matriz y aclara que son notificaciones de accidentes mortales.
- Menciona los controles en el orden de la jerarquía (eliminar, sustituir, ingeniería, administrativo, EPP).
- Cierra recordando que la matriz es preliminar y requiere validación del responsable de SST.
"""


class SafetyTalkError(RuntimeError):
    pass


def generate(matrix: IpercMatrix, scene: dict) -> str:
    lines = [
        f"Actividad: {matrix.project.activity} · Región: {matrix.project.region} · "
        f"Establecimiento: {scene.get('name') or 'no indicado'}",
        f"Descripción: {scene.get('description') or 'no indicada'}",
        "",
    ]
    for hazard in matrix.hazards:
        controls = "; ".join(f"{c.hierarchy_level}: {c.description}" for c in hazard.controls)
        stats = hazard.mtpe_statistics
        lines.append(
            f"- {hazard.hazard} | riesgo: {hazard.risk} | nivel inicial: {hazard.initial_risk.level or 'pendiente'} "
            f"| consecuencias: {', '.join(hazard.consequences)} | controles: {controls} "
            f"| MTPE: {stats.records if stats else 0} notificaciones mortales equivalentes"
        )
    talk = gemini_service.generate_text(f"{PROMPT}\n\nMatriz:\n" + "\n".join(lines))
    if len(talk.split()) < MIN_WORDS:
        raise SafetyTalkError("La charla generada quedó demasiado corta. Intenta de nuevo.")
    return talk
