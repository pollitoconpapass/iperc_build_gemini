from pathlib import Path
from types import SimpleNamespace

import pytest

from app.config import settings
from app.schemas.hazard import HazardReport
from app.services import gemini_service, video_service, vision_service


class FakeModels:
    def __init__(self, parsed=None, text=None):
        self.parsed, self.text = parsed, text

    def generate_content(self, **kwargs):
        return SimpleNamespace(parsed=self.parsed, text=self.text)


def _client(parsed=None, text=None):
    return SimpleNamespace(models=FakeModels(parsed, text))


def test_generate_json_returns_parsed_model(monkeypatch, report):
    monkeypatch.setattr(gemini_service, "_client", _client(parsed=report))
    data = gemini_service.generate_json("prompt", HazardReport)
    assert data["detected_hazards"][0]["name"] == "Cable eléctrico expuesto"


def test_generate_json_invalid_payload_raises(monkeypatch):
    monkeypatch.setattr(gemini_service, "_client", _client(text="no soy json"))
    with pytest.raises(gemini_service.GeminiError, match="JSON"):
        gemini_service.generate_json("prompt", HazardReport)


def test_media_is_inlined_and_mime_is_explicit():
    from app.services.video_service import mime_for

    assert mime_for(Path("clip.mov")) == "video/mov"
    assert mime_for(Path("foto.jpeg")) == "image/jpeg"


def test_small_video_is_not_recompressed(tmp_path):
    path = tmp_path / "clip.mp4"
    path.write_bytes(b"x" * 10)
    assert video_service.compress_video(path) == path


def test_generate_json_reports_api_errors(monkeypatch):
    class Broken:
        def generate_content(self, **kwargs):
            raise RuntimeError("403 PERMISSION_DENIED")

    monkeypatch.setattr(gemini_service, "_client", SimpleNamespace(models=Broken()))
    with pytest.raises(gemini_service.GeminiError, match="403"):
        gemini_service.generate_json("prompt", HazardReport)


def test_write_refuses_to_reference_file(tmp_path):
    with pytest.raises(video_service.MediaError):
        video_service.validate_media(tmp_path / "notas.txt")


def test_oversized_file_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "upload_max_size_mb", 0)
    path = tmp_path / "foto.jpg"
    path.write_bytes(b"x" * 10)
    with pytest.raises(video_service.MediaError, match="límite"):
        video_service.validate_media(path)


def test_long_video_rejected(tmp_path, monkeypatch):
    path = tmp_path / "clip.mp4"
    path.write_bytes(b"x" * 10)
    monkeypatch.setattr(video_service, "probe_duration", lambda path: 45.0)
    with pytest.raises(video_service.MediaError, match="duración|límite|dura"):
        video_service.validate_media(path)


def test_image_accepted(tmp_path):
    path = tmp_path / "foto.png"
    path.write_bytes(b"x" * 10)
    assert video_service.validate_media(path) == "image"


def test_vision_assigns_ids_and_rejects_empty_media(monkeypatch, report):
    monkeypatch.setattr(vision_service.gemini_service, "generate_json", lambda *a, **k: report.model_dump())
    monkeypatch.setattr(vision_service.video_service, "validate_media", lambda path: "image")
    media = [Path("foto.jpg")]
    assert vision_service.analyze({}, media).detected_hazards[0].id == "hazard_001"

    with pytest.raises(video_service.MediaError):
        vision_service.analyze({}, [])


def test_vision_rejects_too_many_images(monkeypatch):
    monkeypatch.setattr(vision_service.video_service, "validate_media", lambda path: "image")
    with pytest.raises(video_service.MediaError, match="Máximo"):
        vision_service.analyze({}, [Path(f"f{i}.jpg") for i in range(video_service.MAX_IMAGES + 1)])
