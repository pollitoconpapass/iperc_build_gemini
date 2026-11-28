from pathlib import Path

import numpy as np
import pytest

from app.config import settings
from app.rag import embeddings, ingestion, retriever, vector_store


def test_clean_drops_headers_and_page_numbers():
    text = "Sistema Normativo de Información Laboral\nArtículo 1.- Objeto\n 12 \n_____________\nfin"
    cleaned = ingestion.clean(text)
    assert "Sistema Normativo" not in cleaned
    assert "12" not in cleaned.splitlines()
    assert "Artículo 1" in cleaned


def test_chunking_splits_by_article(monkeypatch):
    pages = [
        (1, "LEY DE PRUEBA\n" + "Considerando primero. " * 6 + "\nArtículo 1.- Objeto de la ley.\n"
         + "Texto del artículo uno. " * 10),
        (2, "Artículo 2.- Ámbito de aplicación.\n" + "Texto del artículo dos. " * 10),
    ]
    monkeypatch.setattr(ingestion, "extract_pages", lambda path: pages)
    chunks = ingestion.chunk_document(Path("ley-prueba.pdf"), {"document_name": "Ley de prueba", "source": "test"})

    assert [chunk["article_number"] for chunk in chunks] == ["Preámbulo", "1", "2"]
    assert chunks[1]["page_number"] == 1 and chunks[2]["page_number"] == 2
    assert all(chunk["chunk_id"].startswith("ley-prueba-") for chunk in chunks)
    assert chunks[0]["document_name"] == "Ley de prueba"


def test_long_article_is_partitioned():
    parts = ingestion._split_long("Oración de prueba. " * 200)
    assert len(parts) > 1
    assert all(len(part) <= ingestion.MAX_CHUNK_CHARS + 1 for part in parts)


def test_local_store_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "embedding_dim", 3)
    chunks = [{"chunk_id": "a", "content": "riesgo eléctrico"}, {"chunk_id": "b", "content": "caída de altura"}]
    vectors = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float32)
    store = vector_store.NumpyStore(index_dir=tmp_path)
    store.build(chunks, vectors)

    reloaded = vector_store.NumpyStore(index_dir=tmp_path).load()
    assert len(reloaded) == 2
    assert reloaded.search(np.array([1.0, 0.0, 0.0], dtype=np.float32), k=1)[0][0]["chunk_id"] == "a"


def test_retriever_filters_low_scores(report, monkeypatch):
    class FakeStore:
        def search(self, vector, k):
            return [
                ({"document_name": "Ley", "article_number": "57", "content": "texto", "page_number": 18,
                  "source": "s", "chunk_id": "c1"}, 0.91),
                ({"document_name": "Ley", "article_number": "1", "content": "otro", "page_number": 1,
                  "source": "s", "chunk_id": "c2"}, 0.10),
            ]

    monkeypatch.setattr(type(settings), "index_ready", lambda self: True)
    monkeypatch.setattr(vector_store, "get_store", lambda: FakeStore())
    monkeypatch.setattr(embeddings, "embed", lambda texts, task_type=None: np.zeros((len(texts), settings.embedding_dim)))

    refs = retriever.references_for(report.detected_hazards)
    assert len(refs["hazard_001"]) == 1
    assert refs["hazard_001"][0].chunk_id == "c1"
    assert refs["hazard_001"][0].article == "Artículo 57"


def test_retriever_without_index_raises(report, monkeypatch):
    monkeypatch.setattr(type(settings), "index_ready", lambda self: False)
    with pytest.raises(retriever.RetrieverUnavailable):
        retriever.references_for(report.detected_hazards)


def test_embeddings_are_unit_norm(monkeypatch):
    from types import SimpleNamespace

    class FakeModels:
        def embed_content(self, **kwargs):
            return SimpleNamespace(embeddings=[SimpleNamespace(values=[3.0, 4.0] + [0.0] * (settings.embedding_dim - 2))
                                               for _ in kwargs["contents"]])

    monkeypatch.setattr(embeddings.gemini_service, "get_client", lambda: SimpleNamespace(models=FakeModels()))
    vectors = embeddings.embed(["a", "b"])
    assert vectors.shape == (2, settings.embedding_dim)
    assert np.allclose(np.linalg.norm(vectors, axis=1), 1.0)


def test_embeddings_dimension_mismatch_raises(monkeypatch):
    from types import SimpleNamespace

    class FakeModels:
        def embed_content(self, **kwargs):
            return SimpleNamespace(embeddings=[SimpleNamespace(values=[1.0, 0.0])])

    monkeypatch.setattr(embeddings.gemini_service, "get_client", lambda: SimpleNamespace(models=FakeModels()))
    with pytest.raises(Exception, match="forma inesperada"):
        embeddings.embed(["a"])
