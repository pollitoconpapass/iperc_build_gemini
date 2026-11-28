import tempfile
from pathlib import Path

import streamlit as st

from app.config import settings
from app.services import mtpe_service, video_service
from app.ui import common


def render_establishment() -> None:
    st.title("Datos del establecimiento")
    categories = mtpe_service.available_categories()
    with st.form("establishment"):
        activity = st.selectbox("Actividad económica *", categories["activities"])
        region = st.selectbox("Región *", categories["regions"])
        name = st.text_input("Nombre del establecimiento (opcional)")
        description = st.text_area("Descripción de las actividades (opcional)", height=90)
        submitted = st.form_submit_button("Continuar", type="primary", use_container_width=True)

    st.caption("Las opciones de actividad y región son las que existen en el dataset del MTPE, para poder cruzar estadísticas.")
    if submitted:
        st.session_state.scene = {"activity": activity, "region": region, "name": name, "description": description}
        common.go("multimedia")


def render_media() -> None:
    st.title("Video o fotografías")
    st.caption(
        f"Un video de hasta {settings.upload_max_duration_s} s (ideal 20 s) o hasta "
        f"{video_service.MAX_IMAGES} fotos. Tamaño máximo por archivo: {settings.upload_max_size_mb} MB."
    )
    uploads = st.file_uploader(
        "Selecciona el material",
        type=sorted(video_service.VIDEO_EXTENSIONS | video_service.IMAGE_EXTENSIONS),
        accept_multiple_files=True,
    )

    if uploads:
        columns = st.columns(min(len(uploads), 2))
        for column, upload in zip(columns * 4, uploads):
            with column:
                try:
                    if video_service.kind_for(upload.name) == "video":
                        st.video(upload)
                    else:
                        st.image(upload)
                except video_service.MediaError as exc:
                    st.error(str(exc))

    if st.button("Analizar", type="primary", use_container_width=True, disabled=not uploads, key="run_analysis"):
        common.cleanup_media()
        temp_dir = Path(tempfile.mkdtemp(prefix="iperc_"))
        paths = []
        try:
            for upload in uploads:
                path = temp_dir / upload.name
                path.write_bytes(upload.getbuffer())
                video_service.validate_media(path)
                paths.append(path)
            if sum(1 for p in paths if video_service.kind_for(p.name) == "video") > 1:
                raise video_service.MediaError("Solo se admite un video por análisis.")
            if sum(1 for p in paths if video_service.kind_for(p.name) == "image") > video_service.MAX_IMAGES:
                raise video_service.MediaError(f"Máximo {video_service.MAX_IMAGES} fotografías.")
            st.session_state.media_paths = paths
            common.go("procesando")
        except video_service.MediaError as exc:
            common.cleanup_media()
            st.error(str(exc))

    if st.button("Volver", use_container_width=True):
        common.go("establecimiento")


def render() -> None:
    if st.session_state.step == "establecimiento":
        render_establishment()
    else:
        render_media()
