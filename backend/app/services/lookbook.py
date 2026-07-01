"""Shareable lookbook generation.

Bundles a set of chosen products into a lookbook with a generated caption and a
stable, shareable id. Lookbooks are held in-memory (a dict) for the demo; a
production build would persist them and mint real share URLs.
"""
from __future__ import annotations

import hashlib

from app.models.schemas import LookbookRequest, LookbookResponse, Product
from app.services.vector_store import get_store

# In-memory store of generated lookbooks, keyed by id.
_LOOKBOOKS: dict[str, LookbookResponse] = {}


def _caption(title: str, products: list[Product]) -> str:
    if not products:
        return f"{title}: an empty canvas, ready for your next find."
    styles = sorted({p.style for p in products})
    palette = sorted({p.color for p in products})
    lead = styles[0] if styles else "curated"
    return (
        f"{title} — a {lead} edit of {len(products)} pieces in "
        f"{', '.join(palette[:3])}. Mix, match, and make it yours."
    )


def create_lookbook(req: LookbookRequest) -> LookbookResponse:
    store = get_store()
    products = [p for pid in req.product_ids if (p := store.get(pid)) is not None]

    digest = hashlib.sha256(
        (req.title + "|" + ",".join(req.product_ids)).encode()
    ).hexdigest()[:12]
    lookbook_id = f"lb_{digest}"

    total = round(sum(p.price for p in products), 2)
    lookbook = LookbookResponse(
        id=lookbook_id,
        title=req.title,
        note=req.note,
        caption=_caption(req.title, products),
        share_url=f"/lookbook/{lookbook_id}",
        products=products,
        total_price=total,
    )
    _LOOKBOOKS[lookbook_id] = lookbook
    return lookbook


def get_lookbook(lookbook_id: str) -> LookbookResponse | None:
    return _LOOKBOOKS.get(lookbook_id)
