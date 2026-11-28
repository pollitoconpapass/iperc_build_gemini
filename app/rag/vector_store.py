"""Almacén vectorial local.

Interfaz `build` / `search`: el adaptador Vertex AI Vector Search debe implementar las mismas
operaciones cuando se autorice el proyecto y el costo (AGENTS.md §20.3).
"""
import json
from pathlib import Path

import numpy as np

from app.config import settings


class NumpyStore:
    def __init__(self, index_dir: Path | None = None):
        self.index_dir = index_dir or settings.index_dir
        self.chunks: list[dict] = []
        self.vectors = np.zeros((0, settings.embedding_dim), dtype=np.float32)

    @property
    def chunks_path(self) -> Path:
        return self.index_dir / "chunks.json"

    @property
    def vectors_path(self) -> Path:
        return self.index_dir / "vectors.npy"

    def exists(self) -> bool:
        return self.chunks_path.exists() and self.vectors_path.exists()

    def build(self, chunks: list[dict], vectors: np.ndarray) -> None:
        if len(chunks) != len(vectors):
            raise ValueError("La cantidad de chunks y de vectores no coincide.")
        self.chunks = chunks
        self.vectors = vectors.astype(np.float32)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.chunks_path.write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")
        np.save(self.vectors_path, self.vectors)

    def load(self) -> "NumpyStore":
        self.chunks = json.loads(self.chunks_path.read_text(encoding="utf-8"))
        self.vectors = np.load(self.vectors_path).astype(np.float32)
        return self

    def search(self, vector: np.ndarray, k: int = 3) -> list[tuple[dict, float]]:
        if not self.chunks:
            return []
        scores = self.vectors @ vector.astype(np.float32)
        order = np.argsort(-scores)[:k]
        return [(self.chunks[i], float(scores[i])) for i in order]

    def __len__(self) -> int:
        return len(self.chunks)


_store: NumpyStore | None = None


def get_store() -> NumpyStore:
    global _store
    if _store is None:
        _store = NumpyStore().load()
    return _store


def reset_cache() -> None:
    global _store
    _store = None
