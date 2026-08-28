# BIS SmartAssist

AI-powered intelligent assistant for Indian Standards and BIS services, built for SIH 2026 Problem Statement 26107.

Tagline: **Understand Standards. Simplify Compliance.**

## What It Does

BIS SmartAssist helps MSMEs, manufacturers, consumers, and students ask BIS-related questions, search possible standards for products, inspect certification or hallmarking guidance, and see evidence cards for every factual response.

Core rule: **No evidence -> no factual claim.**

The app works in demo/fallback mode without an LLM API key. Demo data is clearly labeled and must be replaced with verified official records before real compliance use.

## Tech Stack

- Frontend: React, Vite, TypeScript, CSS
- Backend: FastAPI, Pydantic, SQLite
- Retrieval: exact lookup + keyword/hybrid SQLite retrieval, optional ChromaDB semantic retrieval with local sentence-transformers embeddings
- Generation: deterministic fallback by default, optional LLM provider interface

## Project Structure

```text
BIS-SmartAssist/
  frontend/
  backend/
  data/
  scripts/
  tests/
  docs/
```

## Setup

```bash
cd BIS-SmartAssist
copy .env.example .env
```

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Environment Variables

See `.env.example`.

- `DEMO_MODE=true` seeds curated demo records at startup.
- `RETRIEVAL_MODE=hybrid` prefers SQLite + Chroma when the local embedding stack is available.
- `LLM_PROVIDER=none` keeps the system in local fallback mode.
- `LLM_PROVIDER=external` is reserved for wiring an external provider behind `LLMProvider`.

## Data Import

Templates are provided in:

- `data/standards/template.json`
- `data/qco/template.csv`

Import verified records:

```bash
python scripts/import_data.py standards data/standards/verified.json
python scripts/build_index.py
```

See `docs/DATA.md`.

## API

- `GET /api/health`
- `POST /api/chat`
- `POST /api/search-standard`
- `GET /api/sources/{id}`
- `GET /api/stats`
- `POST /api/feedback`

API docs are available at `http://localhost:8000/docs`.

## Testing

```bash
cd BIS-SmartAssist
pytest
```

Evaluation prompts live in `tests/evaluation_queries.json`.

## Docker

Docker is optional:

```bash
docker compose up
```

## Limitations

- Demo records are not official compliance advice.
- ChromaDB and local sentence-transformer embeddings are optional. The app automatically falls back to SQLite retrieval if they are unavailable.
- Full-text Indian Standards may be subject to BIS access/licensing restrictions. This project must not bypass those restrictions.

## Future Scope

- Add verified BIS/Gazette datasets.
- Enable ChromaDB and multilingual local embeddings.
- Implement a real external or local LLM adapter.
- Add admin review tools for source freshness and low-confidence query triage.
