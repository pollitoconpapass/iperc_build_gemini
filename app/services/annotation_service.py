"""Marca sobre la foto (o el fotograma del video) dónde está cada peligro, con color de semáforo.

El color sale del nivel de riesgo inicial de la matriz; si está pendiente, de la severidad; si tampoco
hay severidad, gris ("pendiente"). No hace llamadas a Gemini: usa el `box_2d` del análisis visual.
"""
import io
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from app.schemas.hazard import Hazard, HazardReport
from app.schemas.iperc import IpercHazard, IpercMatrix
from app.services import video_service

# Semáforo: (etiqueta, color RGB)
GREEN = ("Leve", (30, 142, 62))
YELLOW = ("Moderado", (242, 183, 5))
ORANGE = ("Importante", (234, 104, 20))
RED = ("Grave", (217, 48, 37))
GRAY = ("Pendiente", (128, 134, 139))

_BY_LEVEL = {"Trivial": GREEN, "Tolerable": GREEN, "Moderado": YELLOW, "Importante": ORANGE, "Intolerable": RED}
_BY_SEVERITY = {"Ligeramente dañino": GREEN, "Dañino": YELLOW, "Extremadamente dañino": RED}
MAX_SIDE = 1600


@dataclass
class Marker:
    number: int
    hazard: str
    label: str
    color: tuple[int, int, int]


@dataclass
class AnnotatedImage:
    title: str
    png: bytes
    markers: list[Marker] = field(default_factory=list)


def color_for(item: IpercHazard) -> tuple[str, tuple[int, int, int]]:
    if item.initial_risk.level in _BY_LEVEL:
        return _BY_LEVEL[item.initial_risk.level]
    if item.initial_risk.severity in _BY_SEVERITY:
        return _BY_SEVERITY[item.initial_risk.severity]
    return GRAY


def _valid_box(box: list[int] | None) -> tuple[float, float, float, float] | None:
    if not box or len(box) != 4:
        return None
    ymin, xmin, ymax, xmax = (min(max(float(v), 0.0), 1000.0) for v in box)
    if ymax - ymin < 5 or xmax - xmin < 5:
        return None
    return ymin, xmin, ymax, xmax


def _font(size: int) -> ImageFont.ImageFont:
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def draw_markers(image: Image.Image, marks: list[tuple[int, tuple[float, float, float, float], tuple[int, int, int]]]) -> bytes:
    """Dibuja un círculo (elipse) alrededor de cada recuadro y un número para cruzarlo con la matriz."""
    image = ImageOps.exif_transpose(image).convert("RGB")
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    width, height = image.size
    stroke = max(4, round(min(width, height) / 160))
    radius = max(14, stroke * 4)
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = _font(round(radius * 1.15))

    for number, (ymin, xmin, ymax, xmax), color in marks:
        left, top, right, bottom = xmin / 1000 * width, ymin / 1000 * height, xmax / 1000 * width, ymax / 1000 * height
        # La elipse inscrita en el recuadro deja fuera las esquinas: se agranda ~20 % para que lo encierre.
        pad_x, pad_y = (right - left) * 0.2 + stroke, (bottom - top) * 0.2 + stroke
        ellipse = [max(left - pad_x, stroke), max(top - pad_y, stroke),
                   min(right + pad_x, width - stroke), min(bottom + pad_y, height - stroke)]
        draw.ellipse(ellipse, fill=(*color, 38))
        draw.ellipse(ellipse, outline=(0, 0, 0, 110), width=stroke + 3)
        draw.ellipse(ellipse, outline=(*color, 255), width=stroke)

        cx = min(max(ellipse[0] + radius * 0.6, radius + 2), width - radius - 2)
        cy = min(max(ellipse[1] + radius * 0.6, radius + 2), height - radius - 2)
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(*color, 255), outline=(255, 255, 255, 255), width=max(2, stroke // 2))
        text_color = (32, 33, 36, 255) if color == YELLOW[1] else (255, 255, 255, 255)
        draw.text((cx, cy), str(number), font=font, fill=text_color, anchor="mm")

    result = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
    buffer = io.BytesIO()
    result.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def _video_frame(path: Path, seconds: float) -> Image.Image:
    with tempfile.TemporaryDirectory(prefix="iperc_frame_") as tmp:
        target = Path(tmp) / "frame.png"
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(seconds, 0):.2f}", "-i", str(path),
                 "-frames:v", "1", str(target)],
                check=True, capture_output=True, timeout=30,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise video_service.MediaError("No se pudo extraer el fotograma del video (¿ffmpeg instalado?).") from exc
        if not target.exists():
            raise video_service.MediaError(f"El video no tiene fotograma en el segundo {seconds:.1f}.")
        return Image.open(target).copy()


def annotate(report: HazardReport, matrix: IpercMatrix, media: list[Path]) -> list[AnnotatedImage]:
    """Una imagen por foto (o por momento del video) con sus peligros marcados."""
    items = {item.id: item for item in matrix.hazards}
    numbers = {item.id: index for index, item in enumerate(matrix.hazards, start=1)}
    images = [path for path in media if video_service.kind_for(path.name) == "image"]
    videos = [path for path in media if video_service.kind_for(path.name) == "video"]

    groups: dict[tuple[str, int | float], list[Hazard]] = {}
    for hazard in report.detected_hazards:
        if hazard.id not in items or _valid_box(hazard.box_2d) is None:
            continue
        if videos:
            key = ("video", round(hazard.timestamp_seconds or 0.0, 1))
        elif images:
            index = hazard.image_index if hazard.image_index is not None and 0 <= hazard.image_index < len(images) else 0
            key = ("image", index)
        else:
            continue
        groups.setdefault(key, []).append(hazard)

    annotated: list[AnnotatedImage] = []
    for (kind, where), hazards in sorted(groups.items(), key=lambda pair: (pair[0][0], pair[0][1])):
        if kind == "video":
            source = _video_frame(videos[0], float(where))
            title = f"Video · segundo {where:.1f}"
        else:
            source = Image.open(images[int(where)])
            title = f"Foto {int(where) + 1}" if len(images) > 1 else "Foto"
        markers, marks = [], []
        for hazard in sorted(hazards, key=lambda h: numbers[h.id]):
            label, color = color_for(items[hazard.id])
            markers.append(Marker(numbers[hazard.id], items[hazard.id].hazard, label, color))
            marks.append((numbers[hazard.id], _valid_box(hazard.box_2d), color))
        annotated.append(AnnotatedImage(title=title, png=draw_markers(source, marks), markers=markers))
    return annotated
