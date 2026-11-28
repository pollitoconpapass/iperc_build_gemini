from pathlib import Path

import pytest

from app.rag import retriever
from app.services import gemini_service, pipeline


def test_pipeline_wires_all_stages(report, statistics, matrix, monkeypatch):
    monkeypatch.setattr(pipeline.vision_service, "analyze", lambda scene, media: report)
    monkeypatch.setattr(pipeline.iperc_service, "collect_statistics", lambda scene, hazards: {"hazard_001": statistics})
    monkeypatch.setattr(pipeline.retriever, "references_for", lambda hazards: {})
    monkeypatch.setattr(pipeline.iperc_service, "build_matrix", lambda scene, rep, stats, refs: matrix)
    monkeypatch.setattr(pipeline.safety_talk_service, "generate", lambda m, scene: "# Charla")
    monkeypatch.setattr(pipeline.excel_service, "build_workbook", lambda m: b"xlsx")

    steps: list[str] = []
    result = pipeline.run_analysis({"activity": "Construcción"}, [Path("foto.jpg")], on_step=steps.append)

    assert result["matrix"] is matrix
    assert result["excel"] == b"xlsx"
    assert result["warnings"] == []
    assert len(steps) == 6
    assert "normativa" in steps[2]


def test_pipeline_degrades_without_index(report, statistics, matrix, monkeypatch):
    monkeypatch.setattr(pipeline.vision_service, "analyze", lambda scene, media: report)
    monkeypatch.setattr(pipeline.iperc_service, "collect_statistics", lambda scene, hazards: {})
    monkeypatch.setattr(pipeline.iperc_service, "build_matrix", lambda scene, rep, stats, refs: matrix)
    monkeypatch.setattr(pipeline.safety_talk_service, "generate", lambda m, scene: "# Charla")
    monkeypatch.setattr(pipeline.excel_service, "build_workbook", lambda m: b"xlsx")
    monkeypatch.setattr(pipeline.retriever, "references_for", lambda hazards: (_ for _ in ()).throw(
        retriever.RetrieverUnavailable("índice no generado")))

    result = pipeline.run_analysis({"activity": "Construcción"}, [Path("foto.jpg")])
    assert result["refs"] == {}
    assert "índice no generado" in result["warnings"][0]


def test_pipeline_fails_when_no_hazards(monkeypatch):
    from app.schemas.hazard import HazardReport

    monkeypatch.setattr(pipeline.vision_service, "analyze", lambda scene, media: HazardReport(scene_summary="vacío"))
    with pytest.raises(pipeline.iperc_service.IpercError, match="No se identificaron peligros"):
        pipeline.run_analysis({}, [Path("foto.jpg")])
