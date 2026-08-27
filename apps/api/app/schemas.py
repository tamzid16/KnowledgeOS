import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints


StrippedName120 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
DisplayName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
DescriptionText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)]
ConversationTitle = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
ChatQuery = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)]
SearchQuery = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: DisplayName


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(ORMModel):
    id: uuid.UUID
    email: EmailStr
    display_name: str
    created_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class CollectionCreate(BaseModel):
    name: StrippedName120
    description: DescriptionText = ""


class CollectionUpdate(BaseModel):
    name: StrippedName120 | None = None
    description: DescriptionText | None = None
    chunk_size: int | None = Field(default=None, ge=300, le=2400)
    chunk_overlap: int | None = Field(default=None, ge=0, le=600)
    top_k: int | None = Field(default=None, ge=1, le=20)
    retrieval_strategy: Literal["semantic", "hybrid"] | None = None
    reranking_enabled: bool | None = None


class CollectionOut(ORMModel):
    id: uuid.UUID
    name: str
    description: str
    chunk_size: int
    chunk_overlap: int
    top_k: int
    retrieval_strategy: str
    reranking_enabled: bool
    created_at: datetime
    updated_at: datetime
    document_count: int = 0


class DocumentOut(ORMModel):
    id: uuid.UUID
    collection_id: uuid.UUID
    original_name: str
    content_type: str
    extension: str
    storage_backend: str
    file_size: int
    status: str
    page_count: int | None
    chunk_count: int
    error_message: str | None
    uploaded_at: datetime
    processed_at: datetime | None


class ChunkSource(BaseModel):
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_name: str
    page_number: int | None
    chunk_index: int
    excerpt: str
    score: float


class ChunkDetail(BaseModel):
    id: uuid.UUID
    document_id: uuid.UUID
    document_name: str
    page_number: int | None
    chunk_index: int
    content: str


class ConversationCreate(BaseModel):
    collection_id: uuid.UUID
    title: ConversationTitle = "New conversation"


class ConversationUpdate(BaseModel):
    title: ConversationTitle


class ConversationOut(ORMModel):
    id: uuid.UUID
    collection_id: uuid.UUID
    user_id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


class MessageOut(ORMModel):
    id: uuid.UUID
    conversation_id: uuid.UUID
    role: str
    content: str
    citations: list[dict]
    latency_ms: int | None
    created_at: datetime


class ConversationDetail(ConversationOut):
    messages: list[MessageOut]


class ChatRequest(BaseModel):
    query: ChatQuery
    top_k: int | None = Field(default=None, ge=1, le=20)


class SearchRequest(BaseModel):
    collection_id: uuid.UUID
    query: SearchQuery
    top_k: int | None = Field(default=None, ge=1, le=20)
    document_ids: list[uuid.UUID] | None = Field(default=None, max_length=100)


class SearchResponse(BaseModel):
    query: str
    rewritten_query: str
    results: list[ChunkSource]
    latency_ms: int


class DashboardStats(BaseModel):
    total_documents: int
    knowledge_collections: int
    questions_asked: int
    average_retrieval_time_ms: int


class EvaluationSummary(BaseModel):
    run_count: int
    retrieval_relevance: float
    answer_groundedness: float
    response_latency_ms: int
    retrieved_chunk_count: float


class EvaluationOut(ORMModel):
    id: uuid.UUID
    collection_id: uuid.UUID
    query: str
    answer: str
    retrieval_relevance: float
    answer_groundedness: float
    response_latency_ms: int
    retrieved_chunk_count: int
    details: dict
    created_at: datetime
