import streamlit as st

from app.config import settings
from app.ui import common, theme


def render() -> None:
    st.title("IPERC al Toque")
    st.subheader("De un video de tu taller a una propuesta de matriz IPERC")
    st.markdown(
        "Graba unos 20 segundos de tu local. La IA identifica peligros visibles, los cruza con "
        "estadísticas oficiales del MTPE y con la normativa peruana, y arma una propuesta de matriz "
        "IPERC con sus medidas preventivas."
    )

    rows = "".join(
        f'<div class="mac-row"><span class="mac-row-icon">{theme.icon(icon_name, 18)}</span>'
        f"<strong>{title}</strong><span>{body}</span></div>"
        for icon_name, title, body in [
            ("camera", "1 · Graba", "Un video corto o hasta 4 fotos del entorno de trabajo."),
            ("sparkles", "2 · Analiza", "Peligros visibles con evidencia y nivel de confianza."),
            ("table", "3 · Descarga", "Matriz IPERC, estadísticas, referencias y Excel."),
        ]
    )
    st.markdown(f'<div class="mac-group">{rows}</div>', unsafe_allow_html=True)

    if st.button("Comenzar análisis", type="primary", use_container_width=True, key="start_analysis"):
        common.go("establecimiento")

    with st.expander("Estado del entorno (diagnóstico)"):
        missing = settings.diagnostics()
        if missing:
            for item in missing:
                st.warning(item)
        else:
            st.success("Todos los servicios están configurados.")

    common.disclaimer()
