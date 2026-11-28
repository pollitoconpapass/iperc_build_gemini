import io

from PIL import Image

from app.schemas.iperc import RiskAssessment
from app.services import annotation_service


def _photo(tmp_path, name="taller.jpg", size=(800, 600)):
    path = tmp_path / name
    Image.new("RGB", size, (200, 200, 200)).save(path)
    return path


def test_traffic_light_colors(matrix):
    hazard = matrix.hazards[0]
    hazard.initial_risk = RiskAssessment(probability="Alta", severity="Extremadamente dañino", level="Intolerable")
    assert annotation_service.color_for(hazard) == annotation_service.RED
    hazard.initial_risk = RiskAssessment(level="Moderado")
    assert annotation_service.color_for(hazard) == annotation_service.YELLOW
    hazard.initial_risk = RiskAssessment(level="Trivial")
    assert annotation_service.color_for(hazard) == annotation_service.GREEN
    # Nivel pendiente: se usa la severidad; sin severidad, gris.
    hazard.initial_risk = RiskAssessment(severity="Dañino")
    assert annotation_service.color_for(hazard) == annotation_service.YELLOW
    hazard.initial_risk = RiskAssessment()
    assert annotation_service.color_for(hazard) == annotation_service.GRAY


def test_annotate_draws_circle_with_hazard_color(report, matrix, tmp_path):
    matrix.hazards[0].initial_risk = RiskAssessment(level="Intolerable")
    report.detected_hazards[0].box_2d = [400, 400, 600, 600]
    report.detected_hazards[0].image_index = 0
    photo = _photo(tmp_path)

    annotated = annotation_service.annotate(report, matrix, [photo])

    assert len(annotated) == 1
    assert [m.number for m in annotated[0].markers] == [1]
    assert annotated[0].markers[0].label == "Grave"
    image = Image.open(io.BytesIO(annotated[0].png)).convert("RGB")
    assert image.size == (800, 600)
    # Recuadro x 320–480 px; la elipse se agranda ~20 %, así que su lado derecho cruza y=300 entre 480 y 560 px.
    red_pixels = sum(
        1 for x in range(480, 560) if image.getpixel((x, 300))[0] > 180 and image.getpixel((x, 300))[1] < 90
    )
    assert red_pixels > 0


def test_annotate_skips_hazards_without_box(report, matrix, tmp_path):
    assert annotation_service.annotate(report, matrix, [_photo(tmp_path)]) == []


def test_annotate_ignores_invalid_boxes_and_bad_index(report, matrix, tmp_path):
    report.detected_hazards[0].box_2d = [500, 500, 500, 500]  # sin área
    report.detected_hazards[0].image_index = 9  # fuera de rango
    assert annotation_service.annotate(report, matrix, [_photo(tmp_path)]) == []

    report.detected_hazards[0].box_2d = [100, 100, 300, 300]
    annotated = annotation_service.annotate(report, matrix, [_photo(tmp_path)])
    assert annotated[0].title == "Foto"
