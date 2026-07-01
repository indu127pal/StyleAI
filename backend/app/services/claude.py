"""GenAI layer: turn free-text / image captions into a structured StyleProfile.

When ``ANTHROPIC_API_KEY`` is set, this calls Claude (Anthropic API) with
structured outputs to extract style attributes and a semantic search query.
When it is absent, a deterministic heuristic parser produces an equivalent
profile so the whole app still runs offline. Both paths return a
(:class:`StyleProfile`, source) tuple where ``source`` is ``"anthropic"`` or
``"heuristic"``.
"""
from __future__ import annotations

import re

from app.config import get_settings
from app.data.catalog import COLORS, STYLES
from app.models.schemas import StyleProfile

# System prompt kept frozen (no interpolated volatile content) so prompt caching
# stays effective across requests. See Anthropic prompt-caching guidance.
_SYSTEM_PROMPT = (
    "You are StyleAI, a fashion stylist that converts a shopper's free-text "
    "description or outfit photo caption into structured style attributes. "
    "Infer the occasion, aesthetic keywords, preferred colors, and garment "
    "types, then craft a concise semantic search query (comma-separated "
    "descriptors) that will match a product catalogue. Prefer concrete, "
    "catalogue-friendly vocabulary over marketing language."
)

_OCCASION_HINTS = {
    "work": "office", "office": "office", "interview": "office",
    "wedding": "formal event", "party": "party", "date": "date night",
    "gym": "athleisure", "beach": "vacation", "vacation": "vacation",
    "casual": "everyday", "everyday": "everyday", "brunch": "brunch",
}

_GARMENT_HINTS = {
    "dress": "Dresses", "dresses": "Dresses",
    "coat": "Outerwear", "jacket": "Outerwear", "blazer": "Outerwear",
    "trouser": "Bottoms", "pant": "Bottoms", "jeans": "Bottoms", "skirt": "Bottoms",
    "sweater": "Knitwear", "knit": "Knitwear", "cardigan": "Knitwear",
    "shirt": "Tops", "blouse": "Tops", "tee": "Tops", "top": "Tops",
    "boot": "Footwear", "sneaker": "Footwear", "heel": "Footwear", "loafer": "Footwear",
    "bag": "Accessories", "scarf": "Accessories", "belt": "Accessories", "hat": "Accessories",
}


def _heuristic_profile(text: str) -> StyleProfile:
    """Deterministic fallback parser — no external calls, fully offline."""
    lowered = text.lower()
    tokens = re.findall(r"[a-z0-9']+", lowered)
    token_set = set(tokens)

    colors = [c for c in COLORS if c in lowered]
    aesthetics = [s for s in STYLES if s in lowered]
    garments = sorted({cat for kw, cat in _GARMENT_HINTS.items() if kw in token_set})
    occasion = next((v for kw, v in _OCCASION_HINTS.items() if kw in token_set), "")

    # Keywords: notable descriptive tokens, minus filler.
    stop = {"a", "an", "the", "for", "with", "and", "to", "of", "in", "my",
            "i", "want", "need", "some", "something", "that", "is", "am",
            "looking", "outfit", "wear", "wearing", "like"}
    keywords = [t for t in tokens if t not in stop and len(t) > 2][:12]

    query_parts = aesthetics + colors + garments + ([occasion] if occasion else []) + keywords
    # Deduplicate while preserving order.
    seen: set[str] = set()
    query = ", ".join(p for p in query_parts if not (p in seen or seen.add(p)))

    return StyleProfile(
        summary=text.strip()[:200],
        occasion=occasion,
        aesthetics=aesthetics,
        colors=colors,
        garments=garments,
        keywords=keywords,
        search_query=query or text.strip(),
    )


def build_profile(text: str | None, image_caption: str | None) -> tuple[StyleProfile, str]:
    """Return (profile, source). ``source`` is 'anthropic' or 'heuristic'."""
    combined = " ".join(p for p in (text, image_caption) if p).strip()
    if not combined:
        return StyleProfile(search_query=""), "heuristic"

    settings = get_settings()
    if not settings.anthropic_enabled:
        return _heuristic_profile(combined), "heuristic"

    try:
        return _anthropic_profile(combined), "anthropic"
    except Exception:
        # Never fail the request because the model call failed — degrade gracefully.
        return _heuristic_profile(combined), "heuristic"


def _anthropic_profile(text: str) -> StyleProfile:
    """Call Claude with structured outputs to extract a StyleProfile."""
    import anthropic  # imported lazily so the dependency is optional

    settings = get_settings()
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    response = client.messages.parse(
        model=settings.anthropic_model,
        max_tokens=settings.max_tokens,
        thinking={"type": "adaptive"},
        system=_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    "Extract structured style attributes for this shopper "
                    f"request and produce a semantic search query:\n\n{text}"
                ),
            }
        ],
        output_format=StyleProfile,
    )
    profile = response.parsed_output
    if profile is None:  # refusal or schema miss — fall back
        return _heuristic_profile(text)
    if not profile.search_query:
        profile.search_query = text
    return profile
