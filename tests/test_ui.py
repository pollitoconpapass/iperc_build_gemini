from pathlib import Path

from streamlit.testing.v1 import AppTest

from app.schemas.statistics import StatisticsResult
from app.services import excel_service

MAIN = Path(__file__).resolve().parent.parent / "app/main.py"


def test_screens_render_without_exceptions(matrix):
    app = AppTest.from_file(str(MAIN), default_timeout=60).run()
    assert not app.exception
    assert app.title[0].value == "IPERC al Toque"

    app.session_state["step"] = "establecimiento"
    app.run()
    assert not app.exception

    app.session_state["step"] = "multimedia"
    app.run()
    assert not app.exception

    hazard = matrix.hazards[0].model_copy(deep=True)
    hazard.mtpe_statistics = hazard.mtpe_statistics.model_copy(
        update={"available": False, "records": 0, "note": "Sin equivalente"})
    hazard.mtpe_context = StatisticsResult(
        available=True, records=133, period="2012–2024", activity="Construcción", region="Lima",
        source="MTPE – SAT", limitations="Solo accidentes mortales.")
    matrix.hazards[0] = hazard

    app.session_state["step"] = "resultados"
    app.session_state["scene"] = {"name": "Taller demo", "activity": "Construcción", "region": "Lima"}
    app.session_state["matrix"] = matrix
    app.session_state["excel"] = excel_service.build_workbook(matrix)
    app.session_state["warnings"] = []
    app.run()
    assert not app.exception
    assert app.title[0].value == "Resultados"
    assert any("Cable eléctrico expuesto" in df.value.to_string() for df in app.dataframe)
    assert any("Referencia general de la actividad" in caption.value for caption in app.caption)
