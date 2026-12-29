from pathlib import Path

from app.core.config import get_settings


class ExtractionError(Exception):
    pass


def extract_pages(file_path: str, file_type: str) -> list[dict]:
    path = Path(file_path)
    if not path.exists():
        raise ExtractionError("File not found")
    suffix = file_type.lower().lstrip(".")
    if suffix == "pdf":
        return _extract_pdf(path)
    if suffix == "docx":
        return _extract_docx(path)
    if suffix in {"png", "jpg", "jpeg"}:
        return _extract_image(path)
    raise ExtractionError(f"Unsupported file type: {file_type}")


def _extract_pdf(path: Path) -> list[dict]:
    try:
        import pymupdf
    except ImportError as exc:
        raise ExtractionError("PDF extraction library is unavailable") from exc

    try:
        document = pymupdf.open(path)
    except Exception as exc:
        raise ExtractionError("The PDF could not be opened. It may be corrupted.") from exc

    pages: list[dict] = []
    try:
        if document.page_count == 0:
            raise ExtractionError("The PDF contains no pages")
        for index, page in enumerate(document, start=1):
            text = (page.get_text("text") or "").strip()
            if not text:
                text = _ocr_pdf_page(page)
            pages.append({"page_number": index, "text": text})
    finally:
        document.close()

    if not any(page["text"].strip() for page in pages):
        raise ExtractionError("No readable text was found in this PDF")
    return pages


def _ocr_pdf_page(page) -> str:
    settings = get_settings()
    if not settings.ocr_enabled:
        return ""
    try:
        import pymupdf
        from PIL import Image
        import io

        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
        image = Image.open(io.BytesIO(pix.tobytes("png")))
        return _ocr_image(image)
    except Exception:
        return ""


def _extract_docx(path: Path) -> list[dict]:
    try:
        from docx import Document as DocxDocument
    except ImportError as exc:
        raise ExtractionError("DOCX extraction library is unavailable") from exc

    try:
        document = DocxDocument(path)
    except Exception as exc:
        raise ExtractionError("The DOCX file could not be opened. It may be corrupted.") from exc

    paragraphs = [p.text.strip() for p in document.paragraphs if p.text and p.text.strip()]
    tables: list[str] = []
    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()]
            if cells:
                tables.append(" | ".join(cells))
    text = "\n".join(paragraphs + tables).strip()
    if not text:
        raise ExtractionError("No readable text was found in this DOCX file")
    return [{"page_number": 1, "text": text}]


def _extract_image(path: Path) -> list[dict]:
    try:
        from PIL import Image
    except ImportError as exc:
        raise ExtractionError("Image processing library is unavailable") from exc

    try:
        image = Image.open(path)
        image.load()
    except Exception as exc:
        raise ExtractionError("The image could not be opened. It may be corrupted.") from exc

    text = _ocr_image(image).strip()
    if not text:
        raise ExtractionError(
            "No text could be extracted from this image. Install Tesseract OCR or upload a text-based PDF/DOCX."
        )
    return [{"page_number": 1, "text": text}]


def _ocr_image(image) -> str:
    settings = get_settings()
    if not settings.ocr_enabled:
        return ""
    try:
        import pytesseract

        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
        return pytesseract.image_to_string(image) or ""
    except Exception:
        return ""
