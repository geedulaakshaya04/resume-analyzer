"""
extractor.py
PDF → plain text extraction.
Primary:  pdfplumber
Fallback: PyMuPDF (fitz)
All errors are caught so the server never crashes.
"""

import io
import re


def _clean(text: str) -> str:
    """Normalise whitespace; remove junk characters."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)   # drop non-ASCII
    return text.strip()


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    """
    Extract text from raw PDF bytes.

    Returns:
        {"text": "...", "error": None}   on success
        {"text": "",    "error": "..."}  on failure
    """
    # ── Attempt 1: pdfplumber ────────────────────────────────────────────────
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        text = "\n".join(pages)
        if text.strip():
            return {"text": _clean(text), "error": None}
    except Exception as e:
        pass  # fall through to PyMuPDF

    # ── Attempt 2: PyMuPDF (fitz) ────────────────────────────────────────────
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        pages = [page.get_text() for page in doc]
        text = "\n".join(pages)
        if text.strip():
            return {"text": _clean(text), "error": None}
    except Exception as e:
        return {"text": "", "error": f"PyMuPDF failed: {str(e)}"}

    return {"text": "", "error": "Could not extract any text from the PDF. It may be scanned/image-based."}
