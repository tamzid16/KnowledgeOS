import hashlib
import re
from dataclasses import dataclass

from app.services.document_parser import ParsedSection


@dataclass(slots=True)
class TextChunk:
    content: str
    page_number: int | None
    chunk_index: int
    content_hash: str
    token_estimate: int


def _split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    normalized = re.sub(r"[ \t]+", " ", text).strip()
    if not normalized:
        return []
    chunks: list[str] = []
    cursor = 0
    while cursor < len(normalized):
        end = min(cursor + chunk_size, len(normalized))
        if end < len(normalized):
            boundary = max(
                normalized.rfind("\n\n", cursor, end),
                normalized.rfind(". ", cursor, end),
                normalized.rfind(" ", cursor, end),
            )
            if boundary > cursor + chunk_size // 2:
                end = boundary + 1
        piece = normalized[cursor:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(normalized):
            break
        cursor = max(end - overlap, cursor + 1)
    return chunks


def chunk_sections(sections: list[ParsedSection], chunk_size: int, overlap: int) -> list[TextChunk]:
    if overlap >= chunk_size:
        raise ValueError("Chunk overlap must be smaller than chunk size")
    result: list[TextChunk] = []
    seen: set[str] = set()
    index = 0
    for section in sections:
        for piece in _split_text(section.text, chunk_size, overlap):
            digest = hashlib.sha256(piece.encode("utf-8")).hexdigest()
            if digest in seen:
                continue
            seen.add(digest)
            result.append(
                TextChunk(
                    content=piece,
                    page_number=section.page_number,
                    chunk_index=index,
                    content_hash=digest,
                    token_estimate=max(1, len(piece) // 4),
                )
            )
            index += 1
    return result
