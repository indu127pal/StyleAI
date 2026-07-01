"""Lookbook generation & retrieval endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import LookbookRequest, LookbookResponse
from app.services.lookbook import create_lookbook, get_lookbook

router = APIRouter(prefix="/api", tags=["lookbook"])


@router.post("/lookbook", response_model=LookbookResponse)
def generate_lookbook(req: LookbookRequest) -> LookbookResponse:
    return create_lookbook(req)


@router.get("/lookbook/{lookbook_id}", response_model=LookbookResponse)
def read_lookbook(lookbook_id: str) -> LookbookResponse:
    lookbook = get_lookbook(lookbook_id)
    if lookbook is None:
        raise HTTPException(status_code=404, detail="Lookbook not found")
    return lookbook
