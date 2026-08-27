from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import structlog
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.core.logging import configure_logging
from app.routers import auth, chat, collections, conversations, dashboard, documents, evaluation, search

settings = get_settings()
log = structlog.get_logger()
configure_logging()
app = FastAPI(
    title="KnowledgeOS API",
    version="0.1.0",
    description="Retrieval-grounded knowledge workspace API",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unexpected_error(_: Request, exc: Exception):
    await log.aerror("unhandled_request_error", error=str(exc), exception_type=type(exc).__name__)
    if settings.environment == "development":
        return JSONResponse(status_code=500, content={"detail": str(exc)})
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health", tags=["system"])
async def health():
    return {"status": "ok", "service": "knowledgeos-api"}


for router in (
    auth.router,
    collections.router,
    documents.router,
    conversations.router,
    chat.router,
    search.router,
    dashboard.router,
    evaluation.router,
):
    app.include_router(router, prefix=settings.api_v1_prefix)
