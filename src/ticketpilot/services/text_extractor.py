# Standard library: CSV and in-memory files
import csv
import io

# PDF and Word readers
from docx import Document as WordFile
from pypdf import PdfReader


# Returns the plain text of a supported file
def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):  # paragraphs only; tables are skipped
        return "\n".join(p.text for p in WordFile(io.BytesIO(data)).paragraphs)
    text = data.decode("utf-8-sig")
    if name.endswith(".csv"):  # each row becomes "column: value" lines
        rows = csv.DictReader(io.StringIO(text))
        return "\n\n".join(
            "\n".join(f"{k}: {v}" for k, v in row.items() if v) for row in rows
        )
    return text