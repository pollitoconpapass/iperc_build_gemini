import pytest

from app.config import settings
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


def test_utf8_copy_with_accents_loads(tmp_path, monkeypatch):
    text = settings.mtpe_dataset_path.read_text(encoding="latin-1")
    path = tmp_path / "copia_utf8.csv"
    path.write_text(text, encoding="utf-8")
    monkeypatch.setattr(settings, "mtpe_dataset_path", path)
    mtpe_service.load_dataset.cache_clear()
    try:
        df = mtpe_service.load_dataset()
        assert len(df) == 2172
        assert "Construcción" in set(df["activity"])
    finally:
        mtpe_service.load_dataset.cache_clear()


def test_official_file_with_lost_accents_still_loads(tmp_path, monkeypatch):
    """El MTPE sirve el CSV con los acentos reemplazados por U+FFFD; debe seguir funcionando."""
    text = settings.mtpe_dataset_path.read_text(encoding="latin-1")
    for accented in "ÁÉÍÓÚÑáéíóúñ":
        text = text.replace(accented, "\ufffd")
    path = tmp_path / "oficial_danado.csv"
    path.write_text(text, encoding="utf-8")
    monkeypatch.setattr(settings, "mtpe_dataset_path", path)
    mtpe_service.load_dataset.cache_clear()
    try:
        df = mtpe_service.load_dataset()
        categories = mtpe_service.available_categories()
        assert len(df) == 2172
        assert len(categories["activities"]) == 16
        assert len(categories["regions"]) == 25
        assert "Construcción" in categories["activities"]
        assert "Áncash" in categories["regions"]
        assert mtpe_service.get_activity_statistics("Construcción", "Lima").records == 133
        assert mtpe_service.get_hazard_context("Fire/Explosion").records > 0
    finally:
        mtpe_service.load_dataset.cache_clear()
