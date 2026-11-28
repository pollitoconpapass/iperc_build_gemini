import pytest

from app.services import iperc_service


def _draft(**overrides):
    base = {
        "id": "hazard_001",
        "activity": "Trabajos eléctricos",
        "task": "Manipulación de instalaciones",
        "hazard": "Cable eléctrico expuesto",
        "category": "Electrical",
        "risk": "Contacto eléctrico",
        "consequences": ["Electrocución"],
        "initial_risk": {"probability": "Alta", "severity": "Extremadamente dañino", "level": "Trivial",
                         "justification": "Exposición diaria"},
        "controls": [{"hierarchy_level": "Ingeniería", "description": "Canalizar el cableado."}],
        "residual_risk": {"probability": "Media", "severity": "Extremadamente dañino", "level": "Moderado"},
    }
    base.update(overrides)
    return {"hazards": [base]}


def test_level_matrix_is_monotonic():
    assert iperc_service.level_for("Baja", "Ligeramente dañino") == "Trivial"
    assert iperc_service.level_for("Alta", "Extremadamente dañino") == "Intolerable"
    assert iperc_service.level_for("Media", "Dañino") == "Moderado"
    assert iperc_service.level_for(None, "Dañino") is None


def test_build_matrix_recalculates_level_and_merges_context(report, statistics, monkeypatch):
    from app.schemas.iperc import LegalReference

    reference = LegalReference(document="Ley N.° 29783", article="Artículo 57", content="Contenido",
                               page=18, source="gob.pe", chunk_id="ley-29783-0066")
    monkeypatch.setattr(iperc_service.gemini_service, "generate_json", lambda *a, **k: _draft())

    matrix = iperc_service.build_matrix(
        {"activity": "Construcción", "region": "Lima"}, report,
        {"hazard_001": statistics, "hazard_002": statistics},
        {"hazard_001": [reference], "hazard_002": []},
    )

    first, second = matrix.hazards
    assert first.initial_risk.level == "Intolerable"  # se descarta el "Trivial" del modelo
    assert any("inconsistente" in item for item in first.observations)
    assert first.residual_risk.level == "Importante"
    assert first.legal_references[0].chunk_id == "ley-29783-0066"
    assert first.mtpe_statistics.records == 24
    assert first.requires_review is True

    assert second.controls == []
    assert any("no devolvió propuesta" in item for item in second.observations)
    assert any("Sin referencia normativa" in item for item in second.observations)
    assert any("baja confianza" in item for item in second.observations)


def test_build_matrix_flags_epp_only_proposal(report, statistics, monkeypatch):
    draft = _draft(controls=[{"hierarchy_level": "EPP", "description": "Guantes dieléctricos."}])
    monkeypatch.setattr(iperc_service.gemini_service, "generate_json", lambda *a, **k: draft)
    matrix = iperc_service.build_matrix({"activity": "Construcción", "region": "Lima"}, report,
                                        {"hazard_001": statistics, "hazard_002": statistics}, {})
    assert any("jerarquía de controles es insuficiente" in item for item in matrix.hazards[0].observations)


def test_build_matrix_without_hazards_raises(report):
    from app.schemas.hazard import HazardReport

    with pytest.raises(iperc_service.IpercError):
        iperc_service.build_matrix({}, HazardReport(scene_summary="vacío"), {}, {})


def test_collect_statistics_uses_tools(report):
    stats = iperc_service.collect_statistics({"activity": "Construcción", "region": "Lima"}, report.detected_hazards)
    assert stats["hazard_001"].available
    assert not stats["hazard_002"].available


def test_unavailable_category_gets_activity_context(report, monkeypatch):
    monkeypatch.setattr(iperc_service.gemini_service, "generate_json", lambda *a, **k: _draft())
    scene = {"activity": "Construcción", "region": "Lima"}
    stats = iperc_service.collect_statistics(scene, report.detected_hazards)
    matrix = iperc_service.build_matrix(scene, report, stats, {})

    electrical, clutter = matrix.hazards
    assert electrical.mtpe_statistics.available
    assert electrical.mtpe_context is None
    assert not clutter.mtpe_statistics.available
    assert clutter.mtpe_context is not None
    assert clutter.mtpe_context.records > 0
    assert clutter.mtpe_context.activity == "Construcción"
