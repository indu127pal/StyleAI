"""StyleAI FastAPI application entrypoint."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import catalog, lookbook, recommend
from app.services.vector_store import get_store

settings = get_settings()

app = FastAPI(
    title="StyleAI API",
    description="AI-powered fashion discovery: describe your style, get matched products.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recommend.router)
app.include_router(catalog.router)
app.include_router(lookbook.router)


@app.on_event("startup")
def warm_index() -> None:
    # Build & embed the catalogue once at startup so the first request is fast.
    get_store()


@app.get("/api/health", tags=["meta"])
def health() -> dict:
    store = get_store()
    return {
        "status": "ok",
        "catalog_size": len(store.products),
        "embedding_dim": store.dim,
        "anthropic_enabled": settings.anthropic_enabled,
        "model": settings.anthropic_model if settings.anthropic_enabled else None,
    }
