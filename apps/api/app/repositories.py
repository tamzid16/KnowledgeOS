import uuid

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Collection, Conversation, Document, User


async def owned_collection(db: AsyncSession, user: User, collection_id: uuid.UUID) -> Collection:
    collection = await db.scalar(
        select(Collection).where(Collection.id == collection_id, Collection.user_id == user.id)
    )
    if collection is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found")
    return collection


async def owned_document(db: AsyncSession, user: User, document_id: uuid.UUID) -> Document:
    document = await db.scalar(
        select(Document)
        .join(Collection)
        .where(Document.id == document_id, Collection.user_id == user.id)
    )
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return document


async def owned_conversation(db: AsyncSession, user: User, conversation_id: uuid.UUID) -> Conversation:
    conversation = await db.scalar(
        select(Conversation)
        .options(selectinload(Conversation.messages))
        .where(Conversation.id == conversation_id, Conversation.user_id == user.id)
    )
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    return conversation


async def collection_document_count(db: AsyncSession, collection_id: uuid.UUID) -> int:
    value = await db.scalar(select(func.count(Document.id)).where(Document.collection_id == collection_id))
    return int(value or 0)
