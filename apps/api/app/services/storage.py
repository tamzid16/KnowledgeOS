import asyncio
import shutil
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

import httpx

from app.config import get_settings

settings = get_settings()


def _supabase_headers() -> dict[str, str]:
    if not settings.supabase_url:
        raise RuntimeError("Supabase storage requires SUPABASE_URL")
    if settings.supabase_secret_key:
        # New sb_secret_* keys are API keys, not JWTs. Sending them as Bearer tokens
        # makes Supabase attempt JWT parsing and reject the request.
        return {"apikey": settings.supabase_secret_key}
    if settings.supabase_service_role_key:
        return {
            "Authorization": f"Bearer {settings.supabase_service_role_key}",
            "apikey": settings.supabase_service_role_key,
        }
    raise RuntimeError(
        "Supabase storage requires SUPABASE_SECRET_KEY (or legacy SUPABASE_SERVICE_ROLE_KEY)"
    )


def _object_url(object_key: str) -> str:
    assert settings.supabase_url
    bucket = settings.supabase_storage_bucket
    return f"{settings.supabase_url.rstrip('/')}/storage/v1/object/{bucket}/{object_key}"


async def persist_local_temp(temp_path: Path, object_key: str, content_type: str) -> tuple[str, str]:
    """Persist an already validated temporary file and return (backend, locator)."""
    backend = settings.storage_backend.lower()
    if backend == "local":
        target = settings.upload_dir / Path(object_key).name
        await asyncio.to_thread(shutil.move, str(temp_path), str(target))
        return "local", str(target)
    if backend == "supabase":
        headers = _supabase_headers() | {"Content-Type": content_type, "x-upsert": "false"}
        async with httpx.AsyncClient(timeout=120) as client:
            with temp_path.open("rb") as source:
                response = await client.post(_object_url(object_key), headers=headers, content=source.read())
            if response.status_code >= 400:
                raise RuntimeError(f"Supabase Storage upload failed ({response.status_code}): {response.text[:300]}")
        temp_path.unlink(missing_ok=True)
        return "supabase", object_key
    raise RuntimeError(f"Unsupported STORAGE_BACKEND: {settings.storage_backend}")


async def read_bytes(storage_backend: str, locator: str) -> bytes:
    if storage_backend == "local":
        return await asyncio.to_thread(Path(locator).read_bytes)
    if storage_backend == "supabase":
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.get(_object_url(locator), headers=_supabase_headers())
            response.raise_for_status()
            return response.content
    raise RuntimeError(f"Unsupported storage backend: {storage_backend}")


async def delete_object(storage_backend: str, locator: str) -> None:
    if storage_backend == "local":
        await asyncio.to_thread(Path(locator).unlink, missing_ok=True)
        return
    if storage_backend == "supabase":
        assert settings.supabase_url
        url = f"{settings.supabase_url.rstrip('/')}/storage/v1/object/{settings.supabase_storage_bucket}"
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.request("DELETE", url, headers=_supabase_headers() | {"Content-Type": "application/json"}, json={"prefixes": [locator]})
            if response.status_code >= 400:
                raise RuntimeError(f"Supabase Storage delete failed ({response.status_code})")
        return
    raise RuntimeError(f"Unsupported storage backend: {storage_backend}")


@asynccontextmanager
async def materialized_path(storage_backend: str, locator: str, suffix: str) -> AsyncIterator[Path]:
    if storage_backend == "local":
        yield Path(locator)
        return
    data = await read_bytes(storage_backend, locator)
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as handle:
        handle.write(data)
        temp_path = Path(handle.name)
    try:
        yield temp_path
    finally:
        temp_path.unlink(missing_ok=True)
