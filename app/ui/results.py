import html
from datetime import datetime

import pandas as pd
import streamlit as st

from app.schemas.hazard import CATEGORY_LABELS
from app.services import annotation_service
from app.ui import common, theme


def _annotated_images() -> None:
    """Fotos o fotogramas con cada peligro encerrado en un rectángulo del color de su nivel de riesgo."""
    annotated = st.session_state.get("annotated") or []
    if not annotated:
        return
    st.markdown("##### Dónde está cada peligro")
    columns = st.columns(2 if len(annotated) > 1 else 1)
    for column, image in zip(columns * len(annotated), annotated):
        with column:
            st.image(image.png, caption=image.title, use_container_width=True)
            st.markdown(
                '<div class="mac-legend">' + "".join(
                    f'<span>{theme.marker_badge(m.number, m.color)}{html.escape(m.hazard)} · {m.label}</span>'
                    for m in image.markers
                ) + "</div>",
                unsafe_allow_html=True,
            )
    st.caption("Ubicación aproximada estimada por la IA: verifícala en el lugar.")
    st.divider()


def _context_note(context) -> None:
    if not context:
        return
    scope = f"{context.activity} · {context.region}" if context.region else context.activity
    st.caption(
        f"Referencia general de la actividad: {context.records} notificaciones de accidentes mortales "
        f"en {scope} ({context.period}). No corresponde a este peligro."
    )


def _hazard_card(hazard, number: int) -> None:
    level = hazard.initial_risk.level or "Pendiente de validación"
    _, color = annotation_service.color_for(hazard)
    st.markdown(
        f'<div class="mac-hazard">{theme.marker_badge(number, color)}<h4>{html.escape(hazard.hazard)}</h4>'
        f"{theme.level_chip(hazard.initial_risk.level)}</div>",
        unsafe_allow_html=True,
    )
    st.caption(f"{CATEGORY_LABELS.get(hazard.category, hazard.category)} · Riesgo: {hazard.risk} · Nivel inicial: {level}")
    left, right = st.columns([3, 2])
    with left:
        st.markdown(f"**Evidencia visual:** {hazard.visual_evidence}")
        st.markdown(f"**Consecuencias:** {', '.join(hazard.consequences) or 'No especificadas'}")
        if hazard.observations:
            st.info(" ".join(hazard.observations))
    with right:
        st.progress(hazard.confidence, text=f"Confianza visual estimada: {hazard.confidence:.0%}")
        if hazard.controls:
            st.markdown("**Controles propuestos**")
            for control in hazard.controls:
                st.markdown(f"- *{control.hierarchy_level}*: {control.description}")
        else:
            st.caption("Controles pendientes de definir.")

    with st.expander("Referencias normativas y estadística"):
        for reference in hazard.legal_references:
            st.markdown(f"**{reference.document} · {reference.article}**")
            st.caption(f"Página {reference.page or '—'} · {reference.source}")
            st.write(reference.content[:900] + ("…" if len(reference.content) > 900 else ""))
        if not hazard.legal_references:
            st.caption("Sin respaldo normativo recuperado para este peligro.")
        stats = hazard.mtpe_statistics
        if stats and stats.available:
            st.metric("Notificaciones de accidentes mortales equivalentes", f"{stats.records}", help=stats.limitations)
            if stats.breakdown:
                st.dataframe(pd.DataFrame(stats.breakdown.items(), columns=["Forma del accidente", "Notificaciones"]),
                             hide_index=True, use_container_width=True)
            st.caption(f"{stats.source} Periodo: {stats.period}. {stats.limitations}")
        else:
            st.caption(stats.note if stats else "Sin estadística equivalente en el dataset.")
            _context_note(hazard.mtpe_context)


def render() -> None:
    matrix = st.session_state.get("matrix")
    if not matrix:
        common.go("home")
        return

    scene = st.session_state.get("scene", {})
    st.title("Resultados")
    st.subheader(scene.get("name") or "Establecimiento analizado")
    st.caption(f"{matrix.project.activity} · {matrix.project.region} · {matrix.project.generated_at}")

    if st.session_state.get("warnings"):
        for warning in st.session_state.warnings:
            st.warning(f"Referencias normativas incompletas: {warning}")

    common.disclaimer()

    summary = pd.DataFrame([
        {
            "Peligro": hazard.hazard,
            "Categoría": CATEGORY_LABELS.get(hazard.category, hazard.category),
            "Riesgo": hazard.risk,
            "Nivel inicial": hazard.initial_risk.level or "Pendiente",
            "Nivel residual": hazard.residual_risk.level or "Pendiente",
            "Confianza": f"{hazard.confidence:.0%}",
            "Controles": len(hazard.controls),
            "Referencias": len(hazard.legal_references),
            "Registros MTPE": hazard.mtpe_statistics.records if hazard.mtpe_statistics else 0,
        }
        for hazard in matrix.hazards
    ])
    st.dataframe(summary, hide_index=True, use_container_width=True)

    tabs = st.tabs(["Peligros y evidencia", "Estadísticas MTPE", "Referencias normativas",
                    "Matriz IPERC", "Medidas preventivas"])
    with tabs[0]:
        _annotated_images()
        for number, hazard in enumerate(matrix.hazards, start=1):
            _hazard_card(hazard, number)
            st.divider()
    with tabs[1]:
        st.caption("Observación visual, estadística oficial y recomendación de IA se muestran por separado a propósito.")
        for hazard in matrix.hazards:
            stats = hazard.mtpe_statistics
            if stats and stats.available:
                st.markdown(f"**{hazard.hazard}**: {stats.records} notificaciones mortales equivalentes "
                            f"({stats.period}) · {stats.activity} · {stats.region}")
            else:
                st.markdown(f"**{hazard.hazard}**: sin categoría equivalente en el dataset.")
                _context_note(hazard.mtpe_context)
        st.caption("Las estadísticas son contexto agregado del MTPE (solo accidentes mortales); "
                   "no son una probabilidad de accidente en este establecimiento.")
    with tabs[2]:
        references = [(h.hazard, r) for h in matrix.hazards for r in h.legal_references]
        if not references:
            st.info("No se recuperó normativa aplicable. No agregamos citas que no podamos respaldar.")
        for hazard_name, reference in references:
            with st.expander(f"{reference.document} · {reference.article} ({hazard_name})"):
                st.caption(f"Página {reference.page or '—'} · {reference.source} · {reference.chunk_id}")
                st.write(reference.content)
    with tabs[3]:
        matrix_rows = [
            {
                "Actividad": h.activity, "Tarea": h.task, "Peligro": h.hazard, "Riesgo": h.risk,
                "Probabilidad": h.initial_risk.probability or "Pendiente",
                "Severidad": h.initial_risk.severity or "Pendiente",
                "Nivel inicial": h.initial_risk.level or "Pendiente",
                "Controles": "\n".join(f"{c.hierarchy_level}: {c.description}" for c in h.controls),
                "Nivel residual": h.residual_risk.level or "Pendiente",
                "Observaciones": " ".join(h.observations),
            }
            for h in matrix.hazards
        ]
        st.dataframe(pd.DataFrame(matrix_rows), hide_index=True, use_container_width=True)
        st.caption(matrix.disclaimer)
    with tabs[4]:
        st.caption("Controles de la matriz, ordenados por jerarquía: primero eliminar o sustituir, el EPP al final.")
        for hazard in matrix.hazards:
            st.markdown(f"**{hazard.hazard}** · nivel inicial: {hazard.initial_risk.level or 'pendiente'}")
            if not hazard.controls:
                st.caption("Sin controles propuestos: requiere definición manual.")
                continue
            for control in hazard.controls:
                st.markdown(f"- *{control.hierarchy_level}*: {control.description}")

    st.divider()
    left, right = st.columns(2)
    left.download_button(
        "Descargar matriz en Excel",
        data=st.session_state.get("excel", b""),
        file_name=f"IPERC_al_Toque_{datetime.now():%Y%m%d_%H%M}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )
    if right.button("Nuevo análisis", use_container_width=True):
        common.reset()
