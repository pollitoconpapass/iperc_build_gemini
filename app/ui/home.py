import streamlit as st

from app.config import settings
from app.ui import common


def render() -> None:
    st.title("IPERC al Toque")
    st.subheader("De un video de tu taller a una propuesta de matriz IPERC")
    st.markdown(
        "Graba unos 20 segundos de tu local. La IA identifica peligros visibles, los cruza con "
        "estadísticas oficiales del MTPE y con la normativa peruana, y arma una propuesta de matriz "
        "IPERC con su charla de seguridad."
    )

    columns = st.columns(3)
    for column, (title, body) in zip(columns, [
        ("1 · Graba", "Un video corto o hasta 4 fotos del entorno de trabajo."),
        ("2 · Analiza", "Peligros visibles con evidencia y nivel de confianza."),
        ("3 · Descarga", "Matriz IPERC, estadísticas, referencias y Excel."),
    ]):
        with column:
            st.markdown(f"**{title}**")
            st.caption(body)

    st.divider()
    if st.button("Comenzar análisis", type="primary", use_container_width=True):
        common.go("establecimiento")

    with st.expander("Estado del entorno (diagnóstico)"):
        missing = settings.diagnostics()
        if missing:
            for item in missing:
                st.warning(item)
        else:
            st.success("Todos los servicios están configurados.")

    common.disclaimer()
