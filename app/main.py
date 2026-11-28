"""IPERC al Toque — entrada de Streamlit.

Ejecutar: streamlit run app/main.py
"""
import sys
from pathlib import Path

# `streamlit run app/main.py` agrega app/ a sys.path, no la raíz del proyecto.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from app.ui import analysis, home, results, theme, upload

st.set_page_config(page_title="IPERC al Toque", page_icon="🦺", layout="wide")

if "step" not in st.session_state:
    st.session_state.step = "home"

step = st.session_state.step
theme.apply(step)
with st.sidebar:
    theme.sidebar(step)
    st.markdown(
        '<p class="mac-sidenote">Propuesta preliminar asistida por IA. '
        "No reemplaza la evaluación de un profesional de SST.</p>",
        unsafe_allow_html=True,
    )
    if step != "home" and st.button("Inicio", use_container_width=True):
        st.session_state.step = "home"
        st.rerun()

if step == "home":
    home.render()
elif step in {"establecimiento", "multimedia"}:
    upload.render()
elif step in {"procesando", "error"}:
    analysis.render()
else:
    results.render()
