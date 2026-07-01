"""Ties the GenAI layer to the vector store to produce recommendations."""
from __future__ import annotations

from app.models.schemas import RecommendRequest, RecommendResponse
from app.services.claude import build_profile
from app.services.vector_store import get_store


def recommend(req: RecommendRequest) -> RecommendResponse:
    """Full flow: text/image → StyleProfile (Claude) → semantic search."""
    profile, source = build_profile(req.text, req.image_caption)
    store = get_store()

    results = store.search(
        query=profile.search_query or (req.text or req.image_caption or ""),
        limit=req.limit,
        max_price=req.max_price,
        categories=req.categories,
    )
    return RecommendResponse(profile=profile, source=source, results=results)
