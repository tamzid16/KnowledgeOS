import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.dependencies import get_current_user
from app.models import EvaluationRun, User
from app.repositories import owned_collection
from app.schemas import EvaluationOut, EvaluationSummary

router = APIRouter(prefix="/evaluation", tags=["evaluation"])


@router.get("/{collection_id}", response_model=list[EvaluationOut])
async def list_runs(collection_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await owned_collection(db, user, collection_id)
    stmt = (
        select(EvaluationRun)
        .where(EvaluationRun.collection_id == collection_id, EvaluationRun.user_id == user.id)
        .order_by(EvaluationRun.created_at.desc())
        .limit(100)
    )
    return list(await db.scalars(stmt))


@router.get("/{collection_id}/summary", response_model=EvaluationSummary)
async def summary(collection_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await owned_collection(db, user, collection_id)
    row = (
        await db.execute(
            select(
                func.count(EvaluationRun.id),
                func.avg(EvaluationRun.retrieval_relevance),
                func.avg(EvaluationRun.answer_groundedness),
                func.avg(EvaluationRun.response_latency_ms),
                func.avg(EvaluationRun.retrieved_chunk_count),
            ).where(EvaluationRun.collection_id == collection_id, EvaluationRun.user_id == user.id)
        )
    ).one()
    return EvaluationSummary(
        run_count=int(row[0] or 0),
        retrieval_relevance=round(float(row[1] or 0), 4),
        answer_groundedness=round(float(row[2] or 0), 4),
        response_latency_ms=int(row[3] or 0),
        retrieved_chunk_count=round(float(row[4] or 0), 2),
    )
