"""Catalogue browse & semantic search endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Query

from app.models.schemas import Product, ScoredProduct, SearchRequest
from app.services.vector_store import get_store

router = APIRouter(prefix="/api", tags=["catalog"])


@router.get("/catalog", response_model=list[Product])
def list_catalog(
    limit: int = Query(24, ge=1, le=100),
    offset: int = Query(0, ge=0),
    category: str | None = None,
) -> list[Product]:
    products = get_store().products
    if category:
        products = [p for p in products if p.category.lower() == category.lower()]
    return products[offset : offset + limit]


@router.get("/categories", response_model=list[str])
def list_categories() -> list[str]:
    return sorted({p.category for p in get_store().products})


@router.get("/product/{product_id}", response_model=Product)
def get_product(product_id: str) -> Product:
    from fastapi import HTTPException

    product = get_store().get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/search", response_model=list[ScoredProduct])
def semantic_search(req: SearchRequest) -> list[ScoredProduct]:
    return get_store().search(req.query, limit=req.limit)
