from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.dependencies import get_current_user
from app.models import Collection, Conversation, Document, Message, RetrievalLog, User
from app.schemas import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
async def stats(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    total_documents = await db.scalar(
        select(func.count(Document.id)).join(Collection).where(Collection.user_id == user.id)
    )
    collections = await db.scalar(select(func.count(Collection.id)).where(Collection.user_id == user.id))
    questions = await db.scalar(
        select(func.count(Message.id)).join(Conversation).where(Conversation.user_id == user.id, Message.role == "user")
    )
    average_ms = await db.scalar(select(func.avg(RetrievalLog.latency_ms)).where(RetrievalLog.user_id == user.id))
    return DashboardStats(
        total_documents=int(total_documents or 0),
        knowledge_collections=int(collections or 0),
        questions_asked=int(questions or 0),
        average_retrieval_time_ms=int(average_ms or 0),
    )
