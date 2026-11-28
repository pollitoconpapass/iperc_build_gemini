"""Configuración central. Nunca registra credenciales."""
import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _path(raw: str | None, default: str) -> Path:
    value = (raw or "").strip() or default
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def _adc_exists() -> bool:
    if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        return True
    config_dir = Path(os.getenv("CLOUDSDK_CONFIG", str(Path.home() / ".config/gcloud")))
    return (config_dir / "application_default_credentials.json").exists()


class Settings(BaseModel):
    # Vertex AI (ADC). GEMINI_API_KEY ya no se usa: la API pública rechaza esta cuenta.
    vertex_project: str = os.getenv("GOOGLE_CLOUD_PROJECT", "").strip()
    vertex_location: str = os.getenv("GOOGLE_CLOUD_LOCATION", "").strip() or "global"
    gemini_model: str = os.getenv("GEMINI_MODEL", "").strip() or "gemini-3.5-flash"
    gemini_vision_model: str = os.getenv("GEMINI_VISION_MODEL", "").strip()
    embedding_model: str = os.getenv("GEMINI_EMBEDDING_MODEL", "").strip() or "text-embedding-005"
    embedding_dim: int = int(os.getenv("EMBEDDING_DIM", "768"))
    inline_video_max_mb: int = int(os.getenv("INLINE_VIDEO_MAX_MB", "8"))

    mtpe_dataset_path: Path = _path(os.getenv("MTPE_DATASET_PATH"), "data/Dataset__Noti_AT_Mort_SAT_0.csv")
    legal_dir: Path = _path(os.getenv("LEGAL_DIR"), "data/legal")
    index_dir: Path = _path(os.getenv("INDEX_DIR"), "data/index")

    upload_max_size_mb: int = int(os.getenv("UPLOAD_MAX_SIZE_MB", "100"))
    upload_max_duration_s: int = int(os.getenv("UPLOAD_MAX_DURATION_SECONDS", "30"))

    vertex_index_endpoint: str = os.getenv("VERTEX_AI_INDEX_ENDPOINT_ID", "").strip()
    vertex_deployed_index: str = os.getenv("VERTEX_AI_DEPLOYED_INDEX_ID", "").strip()

    @property
    def vision_model(self) -> str:
        return self.gemini_vision_model or self.gemini_model

    def gemini_configured(self) -> bool:
        return bool(self.vertex_project)

    def vertex_index_configured(self) -> bool:
        return all([self.vertex_project, self.vertex_index_endpoint, self.vertex_deployed_index])

    def index_ready(self) -> bool:
        return (self.index_dir / "chunks.json").exists() and (self.index_dir / "vectors.npy").exists()

    def diagnostics(self) -> list[str]:
        """Dependencias faltantes. Lista vacía = análisis completo disponible."""
        missing: list[str] = []
        if not self.vertex_project:
            missing.append("GOOGLE_CLOUD_PROJECT ausente: análisis multimodal, matriz, charla y embeddings deshabilitados.")
        elif not _adc_exists():
            missing.append(
                "Vertex AI sin credenciales: ejecuta `gcloud auth application-default login` y "
                f"`gcloud auth application-default set-quota-project {self.vertex_project}`."
            )
        if not self.mtpe_dataset_path.exists():
            missing.append(f"Dataset MTPE no encontrado en {self.mtpe_dataset_path}.")
        if not list(self.legal_dir.glob("*.pdf")):
            missing.append(f"Sin PDFs normativos en {self.legal_dir}.")
        if not self.index_ready():
            missing.append("Índice normativo no generado: ejecuta `python scripts/ingest_documents.py`.")
        return missing


settings = Settings()
