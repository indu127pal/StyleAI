"""Pydantic request/response schemas for the StyleAI API."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Product(BaseModel):
    id: str
    name: str
    brand: str
    category: str
    color: str
    style: str
    season: str
    price: float
    currency: str = "USD"
    image: str
    tags: list[str] = Field(default_factory=list)
    description: str


class ScoredProduct(Product):
    """A catalog product annotated with a similarity score (0..1)."""

    score: float


class StyleProfile(BaseModel):
    """Structured style attributes extracted from free-text or an image."""

    summary: str = ""
    occasion: str = ""
    aesthetics: list[str] = Field(default_factory=list)
    colors: list[str] = Field(default_factory=list)
    garments: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    search_query: str = ""


class RecommendRequest(BaseModel):
    text: str | None = Field(
        default=None,
        description="Free-text description of the user's style or occasion.",
    )
    image_caption: str | None = Field(
        default=None,
        description="Caption/description of an uploaded outfit photo.",
    )
    limit: int = Field(default=12, ge=1, le=48)
    max_price: float | None = Field(default=None, ge=0)
    categories: list[str] | None = None


class RecommendResponse(BaseModel):
    profile: StyleProfile
    source: Literal["anthropic", "heuristic"]
    results: list[ScoredProduct]


class SearchRequest(BaseModel):
    query: str
    limit: int = Field(default=12, ge=1, le=48)


class LookbookRequest(BaseModel):
    title: str = "My StyleAI Lookbook"
    product_ids: list[str] = Field(default_factory=list)
    note: str | None = None


class LookbookResponse(BaseModel):
    id: str
    title: str
    note: str | None
    caption: str
    share_url: str
    products: list[Product]
    total_price: float
    currency: str = "USD"
