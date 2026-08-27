"""Create a demo account, collection, and ingest the bundled Markdown notes."""
import asyncio
import os
import shutil
import sys
from pathlib import Path

API_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(API_ROOT))

from sqlalchemy import select  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.models import Collection, Document, User  # noqa: E402
from app.services.ingestion import process_document  # noqa: E402


async def main() -> None:
    settings = get_settings()
    email = os.getenv("DEMO_EMAIL", "demo@knowledgeos.local")
    password = os.getenv("DEMO_PASSWORD", "knowledgeos-demo")
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == email))
        if user is None:
            user = User(email=email, display_name="KnowledgeOS Demo", password_hash=hash_password(password))
            db.add(user)
            await db.flush()
        collection = await db.scalar(
            select(Collection).where(Collection.user_id == user.id, Collection.name == "AI Engineering Demo")
        )
        if collection is None:
            collection = Collection(
                user_id=user.id,
                name="AI Engineering Demo",
                description="Bundled notes covering transformers, RAG quality, and software architecture.",
            )
            db.add(collection)
            await db.flush()
        existing = set(await db.scalars(select(Document.original_name).where(Document.collection_id == collection.id)))
        created: list[Document] = []
        for source in sorted((API_ROOT / "demo").glob("*.md")):
            if source.name in existing:
                continue
            target = settings.upload_dir / f"demo-{source.stem}-{collection.id.hex[:8]}.md"
            shutil.copyfile(source, target)
            doc = Document(
                collection_id=collection.id,
                original_name=source.name,
                stored_name=str(target),
                content_type="text/markdown",
                extension=".md",
                file_size=target.stat().st_size,
                status="queued",
            )
            db.add(doc)
            created.append(doc)
        await db.commit()
        for doc in created:
            await db.refresh(doc)
            await process_document(doc.id)
    print(f"Demo ready: {email} / {password}")


if __name__ == "__main__":
    asyncio.run(main())
