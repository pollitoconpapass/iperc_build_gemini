from io import BytesIO

from openpyxl import load_workbook

from app.services import excel_service


def test_workbook_has_three_sheets_and_data(matrix):
    data = excel_service.build_workbook(matrix)
    workbook = load_workbook(BytesIO(data))

    assert workbook.sheetnames == ["Matriz IPERC", "Estadísticas MTPE", "Referencias legales"]

    sheet = workbook["Matriz IPERC"]
    assert sheet["A2"].value == "Actividad"
    assert sheet["C3"].value == "Cable eléctrico expuesto"
    assert sheet["I3"].value == "Intolerable"
    assert sheet.auto_filter.ref == "A2:N3"
    assert "C00000" in sheet.cell(5, 1).font.color.rgb  # aviso de propuesta preliminar

    stats = workbook["Estadísticas MTPE"]
    assert stats["D3"].value == 24
    assert stats["A2"].value == "Tipo de accidente"

    legal = workbook["Referencias legales"]
    assert legal["B3"].value == "Artículo 57"
    assert legal.max_row == 3


def test_risk_cell_is_colored(matrix):
    workbook = load_workbook(BytesIO(excel_service.build_workbook(matrix)))
    assert workbook["Matriz IPERC"]["I3"].fill.fgColor.rgb.endswith("FFC7CE")


def test_stats_note_includes_activity_context(matrix):
    from app.schemas.statistics import StatisticsResult

    hazard = matrix.hazards[0].model_copy(deep=True)
    hazard.mtpe_statistics = hazard.mtpe_statistics.model_copy(
        update={"available": False, "records": 0, "note": "Sin equivalente"})
    hazard.mtpe_context = StatisticsResult(
        available=True, records=5, period="2012–2024", activity="Construcción", region="Lima",
        source="MTPE – SAT", limitations="Solo accidentes mortales.")
    matrix.hazards[0] = hazard

    workbook = load_workbook(BytesIO(excel_service.build_workbook(matrix)))
    note = workbook["Estadísticas MTPE"]["H3"].value
    assert "Referencia general de la actividad" in note
    assert "5 notificaciones" in note
