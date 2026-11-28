"""Trocea los PDFs normativos y construye el índice local.

Uso:
    python scripts/ingest_documents.py            # trocea + embeddings + índice
    python scripts/ingest_documents.py --dry-run  # solo trocea e informa (sin API)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import settings  # noqa: E402
from app.rag import embeddings, ingestion, vector_store  # noqa: E402


def main() -> None:
    dry_run = "--dry-run" in sys.argv
    manifest_path = settings.legal_dir / "metadata.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"files": []}
    known = {item["filename"]: item for item in manifest["files"]}

    chunks: list[dict] = []
    for pdf in sorted(settings.legal_dir.glob("*.pdf")):
        document = known.get(pdf.name) or {
            "document_name": pdf.stem,
            "document_type": "Documento",
            "law_number": "",
            "source": str(pdf),
        }
        document_chunks = ingestion.chunk_document(pdf, document)
        chunks.extend(document_chunks)
        print(f"{pdf.name}: {len(document_chunks)} fragmentos")

    if not chunks:
        print("No se generó ningún fragmento. ¿Los PDFs tienen texto o falta tesseract?")
        return

    print(f"Total: {len(chunks)} fragmentos.")
    if dry_run:
        for chunk in chunks[:3]:
            print(f"\n[{chunk['chunk_id']}] Art. {chunk['article_number']} p.{chunk['page_number']}\n{chunk['content'][:300]}…")
        return

    print(f"Generando embeddings con {settings.embedding_model} ({settings.embedding_dim} dims)…")
    vectors = embeddings.embed([chunk["content"] for chunk in chunks])
    vector_store.NumpyStore().build(chunks, vectors)
    print(f"Índice guardado en {settings.index_dir}")


if __name__ == "__main__":
    main()
