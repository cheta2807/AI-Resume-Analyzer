import io

import pdfplumber
from docx import Document


def extract_text(filename: str, data: bytes) -> str:
    """Return plain text from a PDF or DOCX file."""
    name = filename.lower()
    if name.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            text = "\n".join((page.extract_text() or "") for page in pdf.pages)
    elif name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        text = "\n".join(p.text for p in doc.paragraphs)
    else:
        raise ValueError("Unsupported file type. Upload a PDF or DOCX file.")
    text = text.strip()
    if len(text) < 50:
        raise ValueError(
            "Could not read text from this file. It may be a scanned image; "
            "export it as a text-based PDF and try again."
        )
    return text
