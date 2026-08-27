import json
import time
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.dependencies import get_current_user
from app.models import EvaluationRun, Message, RetrievalLog, User
from app.repositories import owned_collection, owned_conversation
from app.schemas import ChatRequest
from app.services.evaluation import answer_groundedness, retrieval_relevance
from app.services.llm import rewrite_query, stream_grounded_answer
from app.services.retrieval import contextualize, retrieve_chunks

router = APIRouter(prefix="/chat", tags=["chat"])


def _event(payload: dict) -> str:
    return json.dumps(payload, separators=(",", ":")) + "\n"


async def _stream_response(
    db: AsyncSession,
    user: User,
    conversation_id: uuid.UUID,
    query: str,
    top_k: int | None,
    replace_message_id: uuid.UUID | None = None,
):
    conversation = await owned_conversation(db, user, conversation_id)
    collection = await owned_collection(db, user, conversation.collection_id)
    history = [m.content for m in conversation.messages if m.role == "user"][-3:]
    rewritten = await rewrite_query(query, history[:-1] if history and history[-1] == query else history)
    rows, retrieval_ms = await retrieve_chunks(db, collection, rewritten, top_k)
    contexts = await contextualize(db, rows)
    budgeted_rows = []
    budgeted_contexts = []
    remaining_chars = 24000
    for row, context in zip(rows, contexts, strict=True):
        if remaining_chars <= 0:
            break
        trimmed = context[:remaining_chars]
        budgeted_rows.append(row)
        budgeted_contexts.append(trimmed)
        remaining_chars -= len(trimmed)
    rows = budgeted_rows
    contexts = budgeted_contexts
    citations = [
        {
            "chunk_id": str(row.chunk_id),
            "document_id": str(row.document_id),
            "document_name": row.document_name,
            "page_number": row.page_number,
            "chunk_index": row.chunk_index,
            "excerpt": row.content[:700],
            "score": round(row.score, 4),
        }
        for row in rows
    ]
    context_block = "\n\n".join(
        f"SOURCE [{i}] {row.document_name}{f' page {row.page_number}' if row.page_number else ''}:\n{context}"
        for i, (row, context) in enumerate(zip(rows, contexts, strict=True), start=1)
    )
    started = time.perf_counter()

    async def generate():
        parts: list[str] = []
        try:
            yield _event({"type": "sources", "citations": citations, "rewritten_query": rewritten})
            async for token in stream_grounded_answer(query, context_block, contexts):
                parts.append(token)
                yield _event({"type": "token", "content": token})
            answer = "".join(parts).strip()
            latency_ms = int((time.perf_counter() - started) * 1000) + retrieval_ms
            if replace_message_id:
                await db.execute(delete(Message).where(Message.id == replace_message_id, Message.conversation_id == conversation.id))
            assistant = Message(
                conversation_id=conversation.id,
                role="assistant",
                content=answer,
                citations=citations,
                latency_ms=latency_ms,
            )
            db.add(assistant)
            db.add(
                RetrievalLog(
                    user_id=user.id,
                    collection_id=collection.id,
                    conversation_id=conversation.id,
                    query=query,
                    rewritten_query=rewritten,
                    strategy=collection.retrieval_strategy,
                    top_k=top_k or collection.top_k,
                    retrieved_chunk_ids=[str(row.chunk_id) for row in rows],
                    relevance_score=(sum(row.score for row in rows) / len(rows)) if rows else 0.0,
                    latency_ms=retrieval_ms,
                )
            )
            db.add(
                EvaluationRun(
                    user_id=user.id,
                    collection_id=collection.id,
                    query=query,
                    answer=answer,
                    retrieval_relevance=retrieval_relevance(query, contexts),
                    answer_groundedness=answer_groundedness(answer, contexts),
                    response_latency_ms=latency_ms,
                    retrieved_chunk_count=len(rows),
                    details={"heuristic": True, "strategy": collection.retrieval_strategy, "rewritten_query": rewritten},
                )
            )
            if conversation.title == "New conversation":
                conversation.title = query.strip().replace("\n", " ")[:80]
            conversation.updated_at = datetime.now(UTC)
            await db.commit()
            await db.refresh(assistant)
            yield _event({"type": "done", "message_id": str(assistant.id), "latency_ms": latency_ms})
        except Exception as exc:  # noqa: BLE001
            await db.rollback()
            yield _event({"type": "error", "detail": str(exc)[:500]})

    return StreamingResponse(generate(), media_type="application/x-ndjson", headers={"Cache-Control": "no-cache"})


@router.post("/{conversation_id}/stream")
async def chat_stream(
    conversation_id: uuid.UUID,
    payload: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    conversation = await owned_conversation(db, user, conversation_id)
    user_message = Message(conversation_id=conversation.id, role="user", content=payload.query.strip(), citations=[])
    db.add(user_message)
    await db.commit()
    return await _stream_response(db, user, conversation_id, payload.query.strip(), payload.top_k)


@router.post("/messages/{message_id}/regenerate")
async def regenerate_message(
    message_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    assistant = await db.scalar(select(Message).where(Message.id == message_id, Message.role == "assistant"))
    if assistant is None:
        raise HTTPException(status_code=404, detail="Assistant message not found")
    conversation = await owned_conversation(db, user, assistant.conversation_id)
    messages = list(conversation.messages)
    try:
        index = next(i for i, item in enumerate(messages) if item.id == assistant.id)
    except StopIteration as exc:
        raise HTTPException(status_code=404, detail="Message not found") from exc
    user_message = next((item for item in reversed(messages[:index]) if item.role == "user"), None)
    if user_message is None:
        raise HTTPException(status_code=409, detail="No user prompt found for this answer")
    return await _stream_response(db, user, conversation.id, user_message.content, None, replace_message_id=assistant.id)
