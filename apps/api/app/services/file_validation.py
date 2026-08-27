import re
from pathlib import Path
from zipfile import BadZipFile, ZipFile

MAX_DOCX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024


def safe_name(filename: str) -> str:
    base = Path(filename).name
    cleaned = re.sub(r"[^A-Za-z0-9._ -]", "_", base).strip(". ")
    return cleaned[:180] or "document"


def validate_upload(path: Path, extension: str, file_size: int) -> None:
    """Perform inexpensive content checks before persisting an uploaded document."""
    if file_size <= 0:
        raise ValueError("The uploaded file is empty")

    extension = extension.lower()
    if extension == ".pdf":
        with path.open("rb") as handle:
            if not handle.read(5).startswith(b"%PDF-"):
                raise ValueError("The file does not have a valid PDF signature")
        return

    if extension == ".docx":
        try:
            with ZipFile(path) as archive:
                names = set(archive.namelist())
                if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                    raise ValueError("The file is not a valid DOCX package")
                expanded_size = sum(item.file_size for item in archive.infolist())
                if expanded_size > MAX_DOCX_UNCOMPRESSED_BYTES:
                    raise ValueError("The DOCX expands beyond the allowed processing size")
        except BadZipFile as exc:
            raise ValueError("The file is not a valid DOCX package") from exc
        return

    if extension in {".txt", ".md", ".markdown"}:
        with path.open("rb") as handle:
            if b"\x00" in handle.read(min(file_size, 64 * 1024)):
                raise ValueError("The text document appears to contain binary data")
        return

    raise ValueError(f"Unsupported file type: {extension}")
