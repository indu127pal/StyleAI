"""GenAI recommendation endpoint."""
from __future__ import annotations

from fastapi import APIRouter

from app.models.schemas import RecommendRequest, RecommendResponse
from app.services.recommender import recommend

router = APIRouter(prefix="/api", tags=["recommend"])


@router.post("/recommend", response_model=RecommendResponse)
def recommend_products(req: RecommendRequest) -> RecommendResponse:
    """Describe a style (or an outfit photo caption) → matched products."""
    return recommend(req)
