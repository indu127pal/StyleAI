"""Application configuration.

Reads settings from environment variables (optionally via a local .env file).
StyleAI runs fully offline; the Anthropic API key is optional. When it is
absent the recommender transparently falls back to a deterministic heuristic
parser so the demo still works end-to-end.
"""
from __future__ import annotations

import os
from functools import lru_cache

try:  # optional dependency, only needed to load a local .env during dev
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv is optional
    pass


class Settings:
    """Runtime settings resolved from the environment."""

    def __init__(self) -> None:
        self.app_name: str = "StyleAI"
        self.anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
        # Latest, most capable default; override via env for cost tuning.
        self.anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-opus-4-8")
        self.max_tokens: int = int(os.getenv("STYLEAI_MAX_TOKENS", "1024"))
        self.catalog_size: int = int(os.getenv("STYLEAI_CATALOG_SIZE", "500"))
        self.embedding_dim: int = int(os.getenv("STYLEAI_EMBEDDING_DIM", "256"))
        # Comma-separated list of allowed CORS origins.
        self.cors_origins: list[str] = os.getenv(
            "STYLEAI_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")

    @property
    def anthropic_enabled(self) -> bool:
        return bool(self.anthropic_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
