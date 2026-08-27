import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.dependencies import get_current_user
from app.models import Collection, Document, User
from app.services.storage import delete_object
from app.repositories import owned_collection
from app.schemas import CollectionCreate, CollectionOut, CollectionUpdate

router = APIRouter(prefix="/collections", tags=["collections"])


def _out(collection: Collection, count: int = 0) -> CollectionOut:
    data = CollectionOut.model_validate(collection)
    data.document_count = count
    return data


@router.get("", response_model=list[CollectionOut])
async def list_collections(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = (
        select(Collection, func.count(Document.id).label("document_count"))
        .outerjoin(Document, Document.collection_id == Collection.id)
        .where(Collection.user_id == user.id)
        .group_by(Collection.id)
        .order_by(Collection.updated_at.desc())
    )
    return [_out(collection, int(count)) for collection, count in (await db.execute(stmt)).all()]


@router.post("", response_model=CollectionOut, status_code=status.HTTP_201_CREATED)
async def create_collection(payload: CollectionCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    collection = Collection(user_id=user.id, name=payload.name.strip(), description=payload.description.strip())
    db.add(collection)
    await db.commit()
    await db.refresh(collection)
    return _out(collection)


@router.get("/{collection_id}", response_model=CollectionOut)
async def get_collection(collection_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    collection = await owned_collection(db, user, collection_id)
    count = await db.scalar(select(func.count(Document.id)).where(Document.collection_id == collection.id))
    return _out(collection, int(count or 0))


@router.patch("/{collection_id}", response_model=CollectionOut)
async def update_collection(collection_id: uuid.UUID, payload: CollectionUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    collection = await owned_collection(db, user, collection_id)
    next_chunk_size = payload.chunk_size if payload.chunk_size is not None else collection.chunk_size
    next_overlap = payload.chunk_overlap if payload.chunk_overlap is not None else collection.chunk_overlap
    if next_overlap >= next_chunk_size:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="Chunk overlap must be smaller than chunk size")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(collection, key, value.strip() if isinstance(value, str) and key in {"name", "description"} else value)
    await db.commit()
    await db.refresh(collection)
    count = await db.scalar(select(func.count(Document.id)).where(Document.collection_id == collection.id))
    return _out(collection, int(count or 0))


@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_collection(collection_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    collection = await owned_collection(db, user, collection_id)
    documents = list(await db.scalars(select(Document).where(Document.collection_id == collection.id)))
    storage_objects = [(doc.storage_backend, doc.stored_name) for doc in documents]
    await db.delete(collection)
    await db.commit()
    for backend, locator in storage_objects:
        try:
            await delete_object(backend, locator)
        except Exception:
            pass
    return Response(status_code=status.HTTP_204_NO_CONTENT)
