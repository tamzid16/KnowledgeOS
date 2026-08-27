from pathlib import Path
from zipfile import ZipFile

import pytest

from app.services.file_validation import validate_upload


def test_pdf_signature_validation(tmp_path: Path):
    path = tmp_path / "paper.pdf"
    path.write_bytes(b"%PDF-1.7\nminimal")
    validate_upload(path, ".pdf", path.stat().st_size)


def test_rejects_spoofed_pdf(tmp_path: Path):
    path = tmp_path / "paper.pdf"
    path.write_text("not a pdf")
    with pytest.raises(ValueError, match="PDF signature"):
        validate_upload(path, ".pdf", path.stat().st_size)


def test_docx_package_validation(tmp_path: Path):
    path = tmp_path / "notes.docx"
    with ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types />")
        archive.writestr("word/document.xml", "<document />")
    validate_upload(path, ".docx", path.stat().st_size)


def test_rejects_binary_text(tmp_path: Path):
    path = tmp_path / "notes.txt"
    path.write_bytes(b"hello\x00world")
    with pytest.raises(ValueError, match="binary"):
        validate_upload(path, ".txt", path.stat().st_size)
