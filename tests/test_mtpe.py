import pytest

from app.services import mtpe_service
from app.tools import mtpe_tools


def test_dataset_shape_and_normalization():
    df = mtpe_service.load_dataset()
    assert len(df) == 2172
    assert not df["activity"].str.contains("ACT. INMOBILIARIAS").any()
    assert "Lima" in set(df["region"])
    assert "LIMA METROPOLITANA" not in set(df["region"])
    assert set(df["sex"]) == {"Hombre", "Mujer"}
    assert "MAYO" not in set(df["month"])
    assert df["year"].min() == 2012 and df["year"].max() == 2024


def test_available_categories_are_canonical():
    categories = mtpe_service.available_categories()
    assert len(categories["activities"]) == 16
    assert len(categories["regions"]) == 25
    assert categories["years"][0] == 2012


def test_filters_count_records():
    result = mtpe_service.get_accident_statistics(region="Lima", start_year=2020)
    assert result.available
    assert result.records > 0
    assert result.filters == {"region": "Lima", "start_year": 2020}
    assert result.period is not None


def test_no_results_is_explicit():
    result = mtpe_service.get_accident_statistics(activity="Pesca", region="Cusco", start_year=2024, end_year=2024)
    assert not result.available
    assert result.records == 0
    assert "No existen registros" in result.note


def test_unknown_filter_raises():
    with pytest.raises(ValueError, match="actividad desconocido"):
        mtpe_service.get_activity_statistics("Futbol")


def test_hazard_context_requires_equivalent_category():
    empty = mtpe_service.get_hazard_context("Order and cleanliness")
    assert not empty.available
    assert "no tiene una categoría equivalente" in empty.note

    electrical = mtpe_service.get_hazard_context("Electrical", "Construcción")
    assert electrical.records > 0
    assert electrical.filters["accident_types"]


def test_duplicates_are_preserved():
    df = mtpe_service.load_dataset()
    assert df.duplicated().sum() > 0  # se documentan, no se eliminan


def test_tool_execution_and_validation():
    payload = mtpe_tools.execute_tool("get_hazard_context", {"category": "Electrical", "region": "Lima"})
    assert payload["available"] is True
    assert payload["source"].startswith("MTPE")

    with pytest.raises(ValueError):
        mtpe_tools.execute_tool("drop_table", {})
    with pytest.raises(Exception):
        mtpe_tools.execute_tool("get_activity_statistics", {"activity": "Futbol"})
    with pytest.raises(Exception):
        mtpe_tools.execute_tool("get_accident_statistics", {"start_year": 1800})
