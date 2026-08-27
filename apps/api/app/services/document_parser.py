from dataclasses import dataclass
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader


@dataclass(slots=True)
class ParsedSection:
    text: str
    page_number: int | None = None


@dataclass(slots=True)
class ParsedDocument:
    sections: list[ParsedSection]
    page_count: int | None


def parse_document(path: Path, extension: str) -> ParsedDocument:
    extension = extension.lower()
    if extension == ".pdf":
        reader = PdfReader(str(path))
        sections = [
            ParsedSection(text=(page.extract_text() or "").strip(), page_number=i + 1)
            for i, page in enumerate(reader.pages)
        ]
        return ParsedDocument(sections=[s for s in sections if s.text], page_count=len(reader.pages))
    if extension == ".docx":
        doc = DocxDocument(str(path))
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return ParsedDocument(sections=[ParsedSection(text="\n\n".join(paragraphs))], page_count=None)
    if extension in {".txt", ".md", ".markdown"}:
        text = path.read_text(encoding="utf-8", errors="replace").strip()
        return ParsedDocument(sections=[ParsedSection(text=text)] if text else [], page_count=None)
    raise ValueError(f"Unsupported file type: {extension}")
