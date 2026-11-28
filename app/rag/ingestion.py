"""Extracción y troceado de documentos normativos por artículo."""
import re
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader

ARTICLE_RE = re.compile(r"^\s*(?:ART[ÍI]CULO|Art[íi]culo|Art\.)\s*([0-9]+[A-Za-z]?)\s*[.\-–—]?", re.MULTILINE)
PAGE_NUMBER_RE = re.compile(r"^\s*(?:P[áa]gina\s*)?\d{1,3}\s*$", re.IGNORECASE)
MAX_CHUNK_CHARS = 1600
OCR_MIN_CHARS = 60
OCR_LANG = "spa"


def _ocr_page(document, index: int) -> str:
    """shortcut: OCR con tesseract solo para PDFs escaneados; si falta el binario o el idioma, devuelve ''."""
    try:
        image = document[index].render(scale=200 / 72).to_pil()
        with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
            image.save(tmp.name)
            result = subprocess.run(
                ["tesseract", tmp.name, "stdout", "-l", OCR_LANG],
                capture_output=True, text=True, timeout=180,
            )
        return result.stdout if result.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def extract_pages(path: Path) -> list[tuple[int, str]]:
    reader = PdfReader(str(path))
    pages, scanned = [], None
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if len(text.strip()) < OCR_MIN_CHARS:
            if scanned is None:
                try:
                    import pypdfium2 as pdfium

                    scanned = pdfium.PdfDocument(str(path))
                except ImportError:
                    pages.append((number, text))
                    continue
            text = _ocr_page(scanned, number - 1) or text
        pages.append((number, text))
    return pages


def clean(text: str) -> str:
    lines = [line.strip() for line in text.splitlines()]
    dropped = (PAGE_NUMBER_RE, re.compile(r"^_{10,}$"), re.compile(r"^Sistema Normativo de Informaci[óo]n Laboral$", re.IGNORECASE))
    lines = [line for line in lines if line and not any(pattern.match(line) for pattern in dropped)]
    return re.sub(r"[ \t]+", " ", "\n".join(lines)).strip()


def _split_long(text: str) -> list[str]:
    if len(text) <= MAX_CHUNK_CHARS:
        return [text]
    parts, current = [], ""
    for sentence in re.split(r"(?<=[.;:])\s+", text):
        if len(current) + len(sentence) + 1 > MAX_CHUNK_CHARS and current:
            parts.append(current.strip())
            current = ""
        current += sentence + " "
    if current.strip():
        parts.append(current.strip())
    return parts


def chunk_document(path: Path, document: dict) -> list[dict]:
    """Un chunk por artículo (o por fragmento si el artículo es muy largo)."""
    chunks: list[dict] = []
    article = "Preámbulo"
    page_start = 1
    buffer = ""

    def flush() -> None:
        nonlocal buffer
        for index, part in enumerate(_split_long(buffer.strip())):
            if len(part) < 80:  # encabezados o ruido
                continue
            chunks.append({
                "chunk_id": f"{path.stem}-{len(chunks) + 1:04d}",
                "document_name": document["document_name"],
                "document_type": document.get("document_type", ""),
                "law_number": document.get("law_number", ""),
                "article_number": article,
                "chapter": None,
                "page_number": page_start,
                "source": document.get("source", path.name),
                "content": part,
                "part": index + 1,
            })
        buffer = ""

    for page_number, raw in extract_pages(path):
        text = clean(raw)
        position = 0
        for match in ARTICLE_RE.finditer(text):
            heading = text[position:match.start()].strip()
            if heading:
                buffer += "\n" + heading
            if match.start() > 0 or buffer:
                flush()
            article = match.group(1)
            page_start = page_number
            position = match.end()
        buffer += "\n" + text[position:]
    flush()
    return chunks
