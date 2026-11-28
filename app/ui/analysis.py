import streamlit as st

from app.services import pipeline
from app.ui import common


def _run_pipeline() -> None:
    scene = st.session_state.get("scene")
    paths = st.session_state.get("media_paths")
    if not scene or not paths:
        common.go("establecimiento")
        return

    steps: list[str] = []
    with st.status("Generando tu propuesta IPERC…", expanded=True) as status:
        def notify(message: str) -> None:
            steps.append(message)
            st.write(message)

        try:
            result = pipeline.run_analysis(scene, paths, on_step=notify)
        except Exception as exc:  # se muestra el error real, sin inventar éxito
            status.update(label="Análisis interrumpido", state="error", expanded=True)
            st.error(str(exc))
            st.session_state.error = str(exc)
            common.go("error")
            return

    for key, value in result.items():
        st.session_state[key] = value
    status.update(label="Análisis completo", state="complete")
    common.go("resultados")


def render() -> None:
    if st.session_state.step == "procesando":
        _run_pipeline()
        return

    st.title("El análisis no terminó")
    st.error(st.session_state.get("error", "Error desconocido."))
    left, right = st.columns(2)
    if left.button("Reintentar", type="primary", use_container_width=True):
        common.go("procesando")
    if right.button("Cargar otro archivo", use_container_width=True):
        common.cleanup_media()
        common.go("multimedia")
