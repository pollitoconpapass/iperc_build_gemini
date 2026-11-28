"""Validación y preparación de archivos multimedia para Vertex AI."""
import mimetypes
import subprocess
from pathlib import Path

from app.config import settings

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm", ".avi", ".m4v"}
MAX_IMAGES = 4

MIME_BY_EXTENSION = {
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
    ".mp4": "video/mp4", ".m4v": "video/mp4", ".mov": "video/mov", ".webm": "video/webm",
    ".avi": "video/avi",
}


class MediaError(ValueError):
    pass


def kind_for(name: str) -> str:
    extension = Path(name).suffix.lower()
    if extension in IMAGE_EXTENSIONS:
        return "image"
    if extension in VIDEO_EXTENSIONS:
        return "video"
    raise MediaError(
        f"Formato no admitido ({extension or 'sin extensión'}). "
        f"Videos: {', '.join(sorted(VIDEO_EXTENSIONS))}. Imágenes: {', '.join(sorted(IMAGE_EXTENSIONS))}."
    )


def mime_for(path: Path) -> str:
    return MIME_BY_EXTENSION.get(path.suffix.lower()) or mimetypes.guess_type(path.name)[0] or "application/octet-stream"


def probe_duration(path: Path) -> float | None:
    """Duración en segundos vía ffprobe; None si no se puede determinar."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True, timeout=20,
        )
        return float(result.stdout.strip())
    except (ValueError, OSError, subprocess.SubprocessError):
        return None


def compress_video(path: Path, max_mb: int | None = None) -> Path:
    """Vertex AI recibe el video inline, así que se recomprime si supera el límite."""
    limit = (max_mb or settings.inline_video_max_mb) * 1024 * 1024
    if path.stat().st_size <= limit:
        return path
    target = path.with_name(f"{path.stem}_inline.mp4")
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(path),
             "-vf", "scale=-2:'min(ih,720)'", "-c:v", "libx264", "-b:v", "900k",
             "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(target)],
            check=True, capture_output=True, timeout=240,
        )
    except subprocess.SubprocessError as exc:
        raise MediaError(f"No se pudo comprimir {path.name} para enviarlo a Vertex AI.") from exc
    if not target.exists() or target.stat().st_size > limit:
        raise MediaError(f"{path.name} sigue superando {max_mb or settings.inline_video_max_mb} MB tras comprimir.")
    return target


def validate_media(path: Path) -> str:
    kind = kind_for(path.name)
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > settings.upload_max_size_mb:
        raise MediaError(f"{path.name} pesa {size_mb:.0f} MB y el límite es {settings.upload_max_size_mb} MB.")
    if kind == "video":
        duration = probe_duration(path)
        if duration is None:
            raise MediaError(f"No se pudo leer la duración de {path.name}.")
        if duration > settings.upload_max_duration_s:
            raise MediaError(
                f"{path.name} dura {duration:.0f}s y el límite es {settings.upload_max_duration_s}s."
            )
    return kind
