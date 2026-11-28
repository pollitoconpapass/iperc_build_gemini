"""IPERC al Toque — entrada de Streamlit.

Ejecutar: streamlit run app/main.py
"""
import sys
from pathlib import Path

# `streamlit run app/main.py` agrega app/ a sys.path, no la raíz del proyecto.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from app.ui import analysis, home, results, upload

st.set_page_config(page_title="IPERC al Toque", page_icon="🦺", layout="wide")

st.markdown(
    """
    <style>
      .block-container {padding-top: 2.2rem; max-width: 1150px;}
      [data-testid="stMetricValue"] {font-size: 1.6rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

if "step" not in st.session_state:
    st.session_state.step = "home"

step = st.session_state.step
with st.sidebar:
    st.markdown("### 🦺 IPERC al Toque")
    st.caption("Propuesta preliminar asistida por IA. No reemplaza la evaluación de un profesional de SST.")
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
