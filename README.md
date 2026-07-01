# 👗 StyleAI — AI-Powered Fashion Recommender

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)](https://typescriptlang.org)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)](https://vitejs.dev)
[![Anthropic](https://img.shields.io/badge/Claude-Opus%204.8-D4A27F)](https://www.anthropic.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

An **AI-powered fashion discovery app**. Shoppers describe their style in plain
language (or upload an outfit photo), and **Claude (Anthropic API)** turns that
into a structured style profile which is matched against a product catalogue
using **semantic vector search**. Save favourites to a persistent wishlist,
compare pieces side by side, and generate a shareable lookbook.

> **Runs fully offline.** No API key required — StyleAI ships with a
> deterministic style-parser fallback and an in-memory `pgvector`-style search
> engine, so the whole flow works out of the box. Add an `ANTHROPIC_API_KEY` to
> upgrade the style-extraction step to the real Claude model.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [How the GenAI Flow Works](#how-the-genai-flow-works)
- [Semantic Search Engine](#semantic-search-engine)
- [API Reference](#api-reference)
- [Environment Variables](#environment-variables)
- [Design Decisions](#design-decisions)
- [License](#license)

---

## Features

| Feature | Description |
| --- | --- |
| 🧠 **GenAI outfit → product match** | Free-text or photo caption → Claude extracts occasion, aesthetics, colours, garments and a semantic query. |
| 🔎 **Semantic search over 500 SKUs** | Hashed bag-of-words embeddings + cosine similarity, exposed exactly like a `pgvector` `ORDER BY embedding <=> query` lookup. |
| 💖 **Wishlist with state persistence** | Saved items survive reloads via `localStorage`. |
| ⚖️ **Comparison drawer** | Pin up to 4 products and compare brand, price, style, colour and season side by side. |
| 🖼️ **Shareable lookbook generation** | Bundle wishlist items into a captioned lookbook with a copy-to-clipboard share link. |
| 🎛️ **Graceful degradation** | Works with **or without** an Anthropic API key — the UI badges which path produced each result. |

---

## Architecture

```
┌────────────────────────────┐         ┌──────────────────────────────────────────┐
│  React + TypeScript (Vite)  │         │            FastAPI backend                 │
│                            │  /api   │                                            │
│  StyleInput ───────────────┼────────▶│  /api/recommend                            │
│  ProductGrid / Cards        │         │     │                                      │
│  Wishlist + Compare (ctx)   │         │     ▼                                      │
│  Lookbook modal             │◀────────┤  claude.py  ──►  Anthropic API (optional)  │
│  localStorage persistence   │  JSON   │     │           └► heuristic fallback       │
└────────────────────────────┘         │     ▼                                      │
                                        │  StyleProfile → vector_store.search()      │
                                        │                    (pgvector-style cosine)  │
                                        │  catalog.py (500 deterministic SKUs)        │
                                        └──────────────────────────────────────────┘
```

The **GenAI step** and the **search step** are decoupled: Claude produces a
`StyleProfile` (structured attributes + a search query), which is then run
through the vector store. Swapping the offline embedding engine for real
Postgres + `pgvector`, or the heuristic parser for the live model, is a
one-file change on either side.

---

## Tech Stack

- **Frontend** — React 18, TypeScript 5, Vite 5, Context API + `localStorage`
- **Backend** — Python 3.10+, FastAPI, Pydantic v2, Uvicorn
- **GenAI** — Anthropic Claude (`claude-opus-4-8`) via the official `anthropic`
  SDK, using **structured outputs** and **adaptive thinking**
- **Search** — In-memory vector store (hashing-trick embeddings + cosine
  similarity) modelling a `pgvector` index

---

## Project Structure

```
StyleAI/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app + CORS + /api/health
│   │   ├── config.py               # env-driven settings (API key optional)
│   │   ├── models/schemas.py       # Pydantic request/response models
│   │   ├── data/catalog.py         # deterministic 500-SKU mock catalogue
│   │   ├── services/
│   │   │   ├── embeddings.py       # dependency-free text embeddings
│   │   │   ├── vector_store.py     # pgvector-style cosine search
│   │   │   ├── claude.py           # Claude call + heuristic fallback
│   │   │   ├── recommender.py      # GenAI → search orchestration
│   │   │   └── lookbook.py         # lookbook generation
│   │   └── routers/                # recommend / catalog / lookbook
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx                 # page shell + state wiring
│   │   ├── api/client.ts           # typed fetch wrapper
│   │   ├── context/StoreContext.tsx# wishlist + compare (persisted)
│   │   ├── hooks/useLocalStorage.ts
│   │   ├── components/             # StyleInput, ProductCard, drawers, modal…
│   │   └── styles/index.css
│   ├── vite.config.ts              # dev proxy → :8000
│   └── package.json
├── .env.example
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+

### 1. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API is now live at **http://localhost:8000** — try
[http://localhost:8000/docs](http://localhost:8000/docs) for interactive Swagger docs.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. Vite proxies `/api/*` to the backend on `:8000`.

### 3. (Optional) Enable the real Claude model

```bash
cp .env.example backend/.env
# edit backend/.env and set ANTHROPIC_API_KEY=sk-ant-...
```

Restart the backend. `/api/health` will report `"anthropic_enabled": true`, and
recommendations will be badged **✦ Claude** in the UI instead of `heuristic`.

---

## How the GenAI Flow Works

1. The shopper submits a description (e.g. *"cozy neutral knitwear for the
   office"*) and/or an outfit photo.
2. **`services/claude.py`** builds a `StyleProfile`:
   - **With an API key** → `client.messages.parse(...)` calls Claude
     (`claude-opus-4-8`) with a frozen system prompt, **adaptive thinking**, and
     a Pydantic **structured-output** schema, guaranteeing a valid, typed
     profile.
   - **Without a key** → a deterministic heuristic parser extracts the same
     attributes using synonym/occasion/garment dictionaries.
   - The model path is wrapped in a `try/except` that falls back to the
     heuristic parser on any error, so a request never fails because of the LLM.
3. The profile's `search_query` is passed to the vector store, which returns the
   top-N products ranked by semantic similarity.

The response includes the extracted profile **and** a `source` field so the
frontend can show which path produced the result.

---

## Semantic Search Engine

`services/embeddings.py` + `services/vector_store.py` implement an offline
stand-in for a `pgvector` similarity index:

- **Embeddings** use the *hashing trick*: each token is hashed into one of
  `EMBEDDING_DIM` buckets with a sign, then the vector is L2-normalised. A small
  synonym map (`cozy → knit/cashmere/wool`, `office → business/tailored`, …)
  bridges casual phrasing to catalogue vocabulary.
- **Search** embeds the query and ranks every product by cosine similarity —
  the same shape as `SELECT ... ORDER BY embedding <=> :query LIMIT k`, with
  optional price and category filters.

Because the interface mirrors a real embedding provider and a `pgvector` column,
you can drop in Anthropic/OpenAI embeddings or Postgres without touching callers.

---

## API Reference

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET`  | `/api/health` | Status, catalogue size, whether Claude is enabled. |
| `POST` | `/api/recommend` | `{ text?, image_caption?, limit?, max_price?, categories? }` → `{ profile, source, results[] }`. |
| `POST` | `/api/search` | `{ query, limit }` → scored products (raw semantic search). |
| `GET`  | `/api/catalog` | Browse the catalogue (`limit`, `offset`, `category`). |
| `GET`  | `/api/categories` | Distinct category list. |
| `GET`  | `/api/product/{id}` | Single product by SKU. |
| `POST` | `/api/lookbook` | `{ title, product_ids[], note? }` → captioned, shareable lookbook. |
| `GET`  | `/api/lookbook/{id}` | Retrieve a generated lookbook. |

**Example**

```bash
curl -X POST http://localhost:8000/api/recommend \
  -H 'Content-Type: application/json' \
  -d '{"text": "old money linen for a summer wedding", "limit": 3}'
```

---

## Environment Variables

All variables are **optional** — see [`.env.example`](./.env.example).

| Variable | Default | Purpose |
| --- | --- | --- |
| `ANTHROPIC_API_KEY` | *(unset)* | Enables the real Claude style-extraction path. |
| `ANTHROPIC_MODEL` | `claude-opus-4-8` | Model used for style extraction. |
| `STYLEAI_MAX_TOKENS` | `1024` | Max output tokens for the model call. |
| `STYLEAI_CATALOG_SIZE` | `500` | Number of generated SKUs. |
| `STYLEAI_EMBEDDING_DIM` | `256` | Embedding vector dimensionality. |
| `STYLEAI_CORS_ORIGINS` | `localhost:5173,…` | Allowed frontend origins. |

---

## Design Decisions

- **Offline-first.** The demo must run for anyone who clones it, so every
  external dependency (LLM, vector DB) has a self-contained fallback. The real
  integrations are drop-in upgrades, not prerequisites.
- **Decoupled GenAI and search.** Claude produces structure; the vector store
  does retrieval. Each can be swapped independently.
- **Deterministic catalogue.** The mock catalogue is seeded, so SKUs, prices,
  and images are stable across restarts — important for reproducible search
  results and shareable lookbooks.
- **Typed end to end.** Pydantic schemas on the backend and mirrored TypeScript
  types on the frontend keep the contract honest.

---

## License

[MIT](./LICENSE)
