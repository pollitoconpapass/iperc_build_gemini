import shutil

import streamlit as st

from app.schemas.iperc import DISCLAIMER


def go(step: str) -> None:
    st.session_state.step = step
    st.rerun()


def cleanup_media() -> None:
    for path in st.session_state.pop("media_paths", []):
        shutil.rmtree(path.parent, ignore_errors=True)


def reset() -> None:
    cleanup_media()
    for key in ["report", "stats", "refs", "matrix", "talk", "excel", "warnings", "scene", "annotated"]:
        st.session_state.pop(key, None)
    go("home")


def disclaimer() -> None:
    st.warning(DISCLAIMER)
