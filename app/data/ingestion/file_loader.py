from io import BytesIO
from typing import Tuple
import os

try:
    import magic  # type: ignore
    HAS_MAGIC = True
except ImportError:
    HAS_MAGIC = False

from app.utils.text import normalize_text


class UnsupportedFileType(Exception):
    pass


def sniff_mime(content: bytes, filename: str = "") -> str:
    """Detect MIME type using magic or file extension fallback."""
    if HAS_MAGIC:
        try:
            mime = magic.Magic(mime=True)
            return mime.from_buffer(content)
        except Exception:
            pass
    
    # Fallback to file extension detection
    if filename:
        ext = os.path.splitext(filename)[1].lower()
        mime_map = {
            ".pdf": "application/pdf",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ".doc": "application/msword",
            ".txt": "text/plain",
        }
        return mime_map.get(ext, "application/octet-stream")
    
    # Default to text if no magic and no filename
    return "text/plain"


def load_file(content: bytes, filename: str = "") -> Tuple[str, str]:
    """Return text and detected mime.
    
    Args:
        content: File binary content
        filename: Optional filename for extension-based detection fallback
    """
    detected_mime = sniff_mime(content, filename)
    if "pdf" in detected_mime:
        return _from_pdf(content), detected_mime
    if "word" in detected_mime or "officedocument" in detected_mime:
        return _from_docx(content), detected_mime
    if detected_mime.startswith("text"):
        return normalize_text(content.decode(errors="ignore")), detected_mime
    raise UnsupportedFileType(f"Unsupported mime type: {detected_mime}")


def _from_pdf(content: bytes) -> str:
    try:
        import pdfplumber  # type: ignore

        with pdfplumber.open(BytesIO(content)) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        return normalize_text(" ".join(pages))
    except ModuleNotFoundError as exc:
        raise UnsupportedFileType("pdfplumber is required to parse PDF files") from exc


def _from_docx(content: bytes) -> str:
    try:
        import docx  # type: ignore

        document = docx.Document(BytesIO(content))
        paragraphs = [p.text for p in document.paragraphs]
        return normalize_text(" ".join(paragraphs))
    except ModuleNotFoundError as exc:
        raise UnsupportedFileType("python-docx is required to parse DOCX files") from exc
