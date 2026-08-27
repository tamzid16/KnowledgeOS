import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Response, UploadFile, status
from fastapi.responses import Response as BinaryResponse
import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db import get_db
from app.dependencies import get_current_user
from app.models import Collection, Document, DocumentChunk, User
from app.repositories import owned_collection, owned_document
from app.schemas import ChunkDetail, DocumentOut
from app.services.file_validation import safe_name, validate_upload
from app.services.ingestion import process_document
from app.services.storage import delete_object, persist_local_temp, read_bytes

router = APIRouter(prefix="/documents", tags=["documents"])
settings = get_settings()
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".markdown"}
ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
    "text/markdown",
    "application/octet-stream",
}


@router.get("/collection/{collection_id}", response_model=list[DocumentOut])
async def list_documents(collection_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await owned_collection(db, user, collection_id)
    docs = await db.scalars(select(Document).where(Document.collection_id == collection_id).order_by(Document.uploaded_at.desc()))
    return list(docs)


@router.post("/collection/{collection_id}", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_document(
    collection_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    collection = await owned_collection(db, user, collection_id)
    original_name = safe_name(file.filename or "document")
    extension = Path(original_name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=415, detail="Supported file types: PDF, DOCX, TXT, Markdown")
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="Unexpected file content type")
    temp = tempfile.NamedTemporaryFile(suffix=extension, delete=False)
    temp_path = Path(temp.name)
    total = 0
    try:
        with temp:
            while chunk := await file.read(1024 * 1024):
                total += len(chunk)
                if total > settings.max_upload_bytes:
                    raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_mb} MB limit")
                temp.write(chunk)
        try:
            validate_upload(temp_path, extension, total)
        except ValueError as exc:
            raise HTTPException(status_code=415, detail=str(exc)) from exc
        object_key = f"{user.id}/{collection_id}/{uuid.uuid4().hex}{extension}"
        storage_backend, locator = await persist_local_temp(temp_path, object_key, file.content_type or "application/octet-stream")
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    document = Document(
        collection_id=collection_id,
        original_name=original_name,
        stored_name=locator,
        storage_backend=storage_backend,
        content_type=file.content_type or "application/octet-stream",
        extension=extension,
        file_size=total,
        status="queued",
    )
    db.add(document)
    collection.updated_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(document)
    background_tasks.add_task(process_document, document.id)
    return document


@router.get("/{document_id}", response_model=DocumentOut)
async def get_document(document_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await owned_document(db, user, document_id)


@router.get("/{document_id}/file")
async def open_document(document_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    document = await owned_document(db, user, document_id)
    try:
        data = await read_bytes(document.storage_backend, document.stored_name)
    except (FileNotFoundError, httpx.HTTPStatusError) as exc:
        raise HTTPException(status_code=404, detail="Stored file not found") from exc
    return BinaryResponse(
        content=data,
        media_type=document.content_type,
        headers={"Content-Disposition": f'inline; filename="{document.original_name}"'},
    )


@router.get("/chunks/{chunk_id}", response_model=ChunkDetail)
async def get_chunk(chunk_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    row = (
        await db.execute(
            select(DocumentChunk, Document.original_name)
            .join(Document, Document.id == DocumentChunk.document_id)
            .join(Collection, Collection.id == Document.collection_id)
            .where(DocumentChunk.id == chunk_id, Collection.user_id == user.id)
        )
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Source chunk not found")
    chunk, name = row
    return ChunkDetail(id=chunk.id, document_id=chunk.document_id, document_name=name, page_number=chunk.page_number, chunk_index=chunk.chunk_index, content=chunk.content)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(document_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    document = await owned_document(db, user, document_id)
    storage_backend, locator = document.storage_backend, document.stored_name
    await db.delete(document)
    await db.commit()
    try:
        await delete_object(storage_backend, locator)
    except Exception:
        pass
    return Response(status_code=status.HTTP_204_NO_CONTENT)
