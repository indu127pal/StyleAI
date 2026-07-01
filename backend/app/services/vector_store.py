"""In-memory vector store — a stand-in for a `pgvector` similarity index.

On startup every catalogue product is embedded once and cached. Queries are
embedded and ranked by cosine similarity. The public API (`search`) mirrors the
shape of a `SELECT ... ORDER BY embedding <=> :query LIMIT k` query so the
storage layer can later be swapped for Postgres + pgvector without touching
callers.
"""
from __future__ import annotations

from functools import lru_cache

from app.config import get_settings
from app.data.catalog import build_catalog
from app.models.schemas import Product, ScoredProduct
from app.services.embeddings import cosine, embed


def _product_document(p: Product) -> str:
    """Flatten a product into the text that gets embedded/indexed."""
    return " ".join(
        [
            p.name, p.brand, p.category, p.color, p.style,
            p.season, p.description, " ".join(p.tags),
        ]
    )


class VectorStore:
    def __init__(self, products: list[Product], dim: int) -> None:
        self.dim = dim
        self.products = products
        self._vectors: dict[str, tuple[float, ...]] = {
            p.id: embed(_product_document(p), dim) for p in products
        }

    def get(self, product_id: str) -> Product | None:
        return next((p for p in self.products if p.id == product_id), None)

    def search(
        self,
        query: str,
        limit: int = 12,
        max_price: float | None = None,
        categories: list[str] | None = None,
    ) -> list[ScoredProduct]:
        q = embed(query, self.dim)
        cats = {c.lower() for c in categories} if categories else None

        scored: list[ScoredProduct] = []
        for p in self.products:
            if max_price is not None and p.price > max_price:
                continue
            if cats and p.category.lower() not in cats:
                continue
            score = cosine(q, self._vectors[p.id])
            scored.append(ScoredProduct(**p.model_dump(), score=round(score, 4)))

        scored.sort(key=lambda x: x.score, reverse=True)
        return scored[:limit]


@lru_cache
def get_store() -> VectorStore:
    settings = get_settings()
    catalog = build_catalog(settings.catalog_size)
    return VectorStore(catalog, settings.embedding_dim)
