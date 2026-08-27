import asyncio
import math
import time
import uuid
from dataclasses import dataclass
from functools import lru_cache

from sqlalchemy import desc, func, literal_column, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models import Collection, Document, DocumentChunk
from app.services.embeddings import embed_query

settings = get_settings()


@dataclass(slots=True)
class RetrievedChunk:
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_name: str
    page_number: int | None
    chunk_index: int
    content: str
    content_hash: str
    score: float


@lru_cache(maxsize=1)
def get_reranker():
    from sentence_transformers import CrossEncoder
    return CrossEncoder(settings.reranker_model)


def _sigmoid(value: float) -> float:
    try:
        return 1 / (1 + math.exp(-value))
    except OverflowError:
        return 0.0 if value < 0 else 1.0


async def _rerank(query: str, rows: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
    if not rows:
        return []
    try:
        pairs = [(query, row.content) for row in rows]
        def predict():
            return get_reranker().predict(pairs, show_progress_bar=False)
        scores = await asyncio.to_thread(predict)
        for row, score in zip(rows, scores, strict=True):
            row.score = 0.35 * row.score + 0.65 * _sigmoid(float(score))
        rows.sort(key=lambda item: item.score, reverse=True)
    except Exception:  # reranking remains optional if model download/runtime is unavailable
        rows.sort(key=lambda item: item.score, reverse=True)
    return rows[:top_k]


async def retrieve_chunks(
    db: AsyncSession,
    collection: Collection,
    query: str,
    top_k: int | None = None,
    document_ids: list[uuid.UUID] | None = None,
) -> tuple[list[RetrievedChunk], int]:
    started = time.perf_counter()
    k = top_k or collection.top_k
    candidate_k = min(max(k * 4, 12), 60)
    vector = await asyncio.to_thread(embed_query, query)
    distance = DocumentChunk.embedding.cosine_distance(vector)
    semantic_stmt = (
        select(DocumentChunk, Document.original_name, (1 - distance).label("score"))
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(Document.collection_id == collection.id, Document.status == "ready")
        .order_by(distance)
        .limit(candidate_k)
    )
    if document_ids:
        semantic_stmt = semantic_stmt.where(Document.id.in_(document_ids))
    semantic_rows = (await db.execute(semantic_stmt)).all()
    merged: dict[uuid.UUID, RetrievedChunk] = {}
    for chunk, name, score in semantic_rows:
        merged[chunk.id] = RetrievedChunk(
            chunk_id=chunk.id,
            document_id=chunk.document_id,
            document_name=name,
            page_number=chunk.page_number,
            chunk_index=chunk.chunk_index,
            content=chunk.content,
            content_hash=chunk.content_hash,
            score=max(0.0, float(score or 0.0)),
        )

    if collection.retrieval_strategy == "hybrid":
        english = literal_column("'english'")
        document_vector = func.to_tsvector(english, DocumentChunk.content)
        query_vector = func.plainto_tsquery(english, query)
        lexical_score = func.ts_rank_cd(document_vector, query_vector)
        lexical_stmt = (
            select(DocumentChunk, Document.original_name, lexical_score.label("score"))
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(
                Document.collection_id == collection.id,
                Document.status == "ready",
                document_vector.op("@@")(query_vector),
            )
            .order_by(desc(lexical_score))
            .limit(candidate_k)
        )
        if document_ids:
            lexical_stmt = lexical_stmt.where(Document.id.in_(document_ids))
        for chunk, name, score in (await db.execute(lexical_stmt)).all():
            lexical = float(score or 0.0)
            normalized = lexical / (1.0 + lexical)
            existing = merged.get(chunk.id)
            if existing:
                existing.score = 0.72 * existing.score + 0.28 * normalized
            else:
                merged[chunk.id] = RetrievedChunk(
                    chunk_id=chunk.id,
                    document_id=chunk.document_id,
                    document_name=name,
                    page_number=chunk.page_number,
                    chunk_index=chunk.chunk_index,
                    content=chunk.content,
                    content_hash=chunk.content_hash,
                    score=0.28 * normalized,
                )

    candidates = sorted(merged.values(), key=lambda row: row.score, reverse=True)
    unique: list[RetrievedChunk] = []
    seen_hashes: set[str] = set()
    for row in candidates:
        if row.content_hash in seen_hashes:
            continue
        seen_hashes.add(row.content_hash)
        unique.append(row)
    if collection.reranking_enabled:
        unique = await _rerank(query, unique[: max(k * 3, k)], k)
    else:
        unique = unique[:k]
    latency_ms = int((time.perf_counter() - started) * 1000)
    return unique, latency_ms


async def contextualize(db: AsyncSession, rows: list[RetrievedChunk]) -> list[str]:
    contexts: list[str] = []
    for row in rows:
        stmt = (
            select(DocumentChunk.content)
            .where(
                DocumentChunk.document_id == row.document_id,
                DocumentChunk.chunk_index.between(max(0, row.chunk_index - 1), row.chunk_index + 1),
            )
            .order_by(DocumentChunk.chunk_index)
        )
        neighbors = list((await db.scalars(stmt)).all())
        contexts.append("\n".join(neighbors) if neighbors else row.content)
    return contexts
