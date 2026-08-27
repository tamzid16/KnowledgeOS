import asyncio
import uuid
from datetime import UTC, datetime

import structlog
from sqlalchemy import delete, select

from app.db import SessionLocal
from app.models import Collection, Document, DocumentChunk, DocumentStatus
from app.services.chunking import chunk_sections
from app.services.document_parser import parse_document
from app.services.embeddings import embed_texts
from app.services.storage import materialized_path

log = structlog.get_logger()


async def process_document(document_id: uuid.UUID) -> None:
    async with SessionLocal() as db:
        document = await db.scalar(select(Document).where(Document.id == document_id))
        if document is None:
            return
        collection = await db.scalar(select(Collection).where(Collection.id == document.collection_id))
        if collection is None:
            return
        document.status = DocumentStatus.processing.value
        document.error_message = None
        await db.commit()
        try:
            async with materialized_path(document.storage_backend, document.stored_name, document.extension) as path:
                parsed = await asyncio.to_thread(parse_document, path, document.extension)
            chunks = chunk_sections(parsed.sections, collection.chunk_size, collection.chunk_overlap)
            vectors = await asyncio.to_thread(embed_texts, [chunk.content for chunk in chunks])
            await db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.id))
            for chunk, vector in zip(chunks, vectors, strict=True):
                db.add(
                    DocumentChunk(
                        document_id=document.id,
                        chunk_index=chunk.chunk_index,
                        page_number=chunk.page_number,
                        content=chunk.content,
                        content_hash=chunk.content_hash,
                        token_estimate=chunk.token_estimate,
                        metadata_json={"source": document.original_name},
                        embedding=vector,
                    )
                )
            document.page_count = parsed.page_count
            document.chunk_count = len(chunks)
            document.status = DocumentStatus.ready.value
            document.processed_at = datetime.now(UTC)
            await db.commit()
            await log.ainfo("document_processed", document_id=str(document.id), chunks=len(chunks))
        except Exception as exc:  # noqa: BLE001
            await db.rollback()
            document = await db.scalar(select(Document).where(Document.id == document_id))
            if document is not None:
                document.status = DocumentStatus.failed.value
                document.error_message = str(exc)[:1000]
                await db.commit()
            await log.aerror("document_processing_failed", document_id=str(document_id), error=str(exc))
