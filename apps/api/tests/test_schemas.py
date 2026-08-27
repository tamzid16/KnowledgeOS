import uuid

import pytest
from pydantic import ValidationError

from app.schemas import ChatRequest, CollectionCreate, SearchRequest


def test_collection_name_is_trimmed():
    payload = CollectionCreate(name="  Research  ", description="  papers  ")
    assert payload.name == "Research"
    assert payload.description == "papers"


def test_whitespace_only_chat_query_is_rejected():
    with pytest.raises(ValidationError):
        ChatRequest(query="   ")


def test_search_document_filter_is_bounded():
    ids = [uuid.uuid4() for _ in range(101)]
    with pytest.raises(ValidationError):
        SearchRequest(collection_id=uuid.uuid4(), query="RAG", document_ids=ids)
