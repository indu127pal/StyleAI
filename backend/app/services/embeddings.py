"""Lightweight, dependency-free text embeddings.

To keep StyleAI runnable offline (no model download, no API), we use a hashed
bag-of-words embedding: each token is hashed into a fixed number of buckets and
its weight accumulated, then the vector is L2-normalised. This is the classic
"hashing trick" and yields a stable, deterministic vector where lexical overlap
translates into cosine similarity — good enough to demonstrate semantic ranking.

The interface (`embed`) mirrors what a real embedding provider would expose, so
swapping in Anthropic/OpenAI embeddings or a pgvector column is a one-file change.
"""
from __future__ import annotations

import hashlib
import math
import re
from functools import lru_cache

_TOKEN_RE = re.compile(r"[a-z0-9]+")

# Curated synonym expansion so casual phrasing maps onto catalogue vocabulary.
_SYNONYMS: dict[str, list[str]] = {
    "cozy": ["knit", "cashmere", "wool", "warm"],
    "comfy": ["relaxed", "oversized", "knit"],
    "formal": ["tailored", "business", "silk"],
    "office": ["business", "tailored", "poplin"],
    "work": ["business", "tailored"],
    "date": ["silk", "slip", "dress"],
    "beach": ["linen", "summer", "coastal"],
    "gym": ["athleisure", "relaxed"],
    "warm": ["wool", "knit", "coat", "winter"],
    "elegant": ["silk", "tailored", "old money"],
    "edgy": ["streetwear", "grunge", "leather"],
    "neutral": ["ivory", "camel", "cream", "sand", "charcoal"],
}


def _tokenize(text: str) -> list[str]:
    tokens = _TOKEN_RE.findall(text.lower())
    expanded: list[str] = []
    for tok in tokens:
        expanded.append(tok)
        expanded.extend(_SYNONYMS.get(tok, []))
    return expanded


@lru_cache(maxsize=4096)
def embed(text: str, dim: int = 256) -> tuple[float, ...]:
    """Return an L2-normalised embedding for `text` as a tuple (hashable/cacheable)."""
    vec = [0.0] * dim
    for token in _tokenize(text):
        h = int(hashlib.md5(token.encode()).hexdigest(), 16)
        bucket = h % dim
        sign = 1.0 if (h >> 8) % 2 == 0 else -1.0
        vec[bucket] += sign
    norm = math.sqrt(sum(v * v for v in vec))
    if norm == 0:
        return tuple(vec)
    return tuple(v / norm for v in vec)


def cosine(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    """Cosine similarity of two equal-length vectors (already normalised → dot)."""
    return sum(x * y for x, y in zip(a, b))
