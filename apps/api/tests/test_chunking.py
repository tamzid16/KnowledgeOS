from app.services.chunking import chunk_sections
from app.services.document_parser import ParsedSection


def test_chunking_preserves_page_and_deduplicates():
    sections = [
        ParsedSection("Alpha beta gamma. " * 80, page_number=1),
        ParsedSection("Alpha beta gamma. " * 80, page_number=2),
    ]
    chunks = chunk_sections(sections, chunk_size=300, overlap=50)
    assert chunks
    assert chunks[0].page_number == 1
    assert len({chunk.content_hash for chunk in chunks}) == len(chunks)
    assert all(chunk.token_estimate > 0 for chunk in chunks)


def test_overlap_must_be_smaller_than_chunk_size():
    try:
        chunk_sections([ParsedSection("text")], chunk_size=300, overlap=300)
    except ValueError as exc:
        assert "overlap" in str(exc).lower()
    else:
        raise AssertionError("Expected invalid overlap to raise")
