import time

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.dependencies import get_current_user
from app.models import RetrievalLog, User
from app.repositories import owned_collection
from app.schemas import ChunkSource, SearchRequest, SearchResponse
from app.services.llm import rewrite_query
from app.services.retrieval import retrieve_chunks

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=SearchResponse)
async def semantic_search(payload: SearchRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    started = time.perf_counter()
    collection = await owned_collection(db, user, payload.collection_id)
    rewritten = await rewrite_query(payload.query, [])
    rows, retrieval_ms = await retrieve_chunks(db, collection, rewritten, payload.top_k, payload.document_ids)
    results = [
        ChunkSource(
            chunk_id=row.chunk_id,
            document_id=row.document_id,
            document_name=row.document_name,
            page_number=row.page_number,
            chunk_index=row.chunk_index,
            excerpt=row.content,
            score=round(row.score, 4),
        )
        for row in rows
    ]
    total_ms = int((time.perf_counter() - started) * 1000)
    db.add(
        RetrievalLog(
            user_id=user.id,
            collection_id=collection.id,
            query=payload.query,
            rewritten_query=rewritten,
            strategy=collection.retrieval_strategy,
            top_k=payload.top_k or collection.top_k,
            retrieved_chunk_ids=[str(row.chunk_id) for row in rows],
            relevance_score=(sum(row.score for row in rows) / len(rows)) if rows else 0.0,
            latency_ms=retrieval_ms,
        )
    )
    await db.commit()
    return SearchResponse(query=payload.query, rewritten_query=rewritten, results=results, latency_ms=total_ms)
