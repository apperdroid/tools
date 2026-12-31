# Architecture

## Product modes

- **Project discovery:** find and rank individual projects for a requirement.
- **Solution discovery:** decompose a requirement into capabilities and propose components that collectively cover them.

Both modes reuse repository metadata, documentation, evidence and scoring. Solution assembly is a candidate generator, not a compatibility proof.

## Runtime components

- Next.js UI (`frontend/`)
- FastAPI application (`backend/app/main.py`)
- GitHub public API adapter (`discovery/github.py`)
- Tiered analysis pipeline (`analysis/pipeline.py`)
- Static T3 inspection (`analysis/deep.py`)
- AI provider interface and router (`providers/`)
- PostgreSQL/pgvector-ready data model (`db/`)
- Redis/Celery worker foundation (`workers/`)

## Discovery flow

1. Extract or deterministically parse user requirements.
2. Expand into multiple GitHub repository search concepts.
3. Deduplicate by immutable GitHub repository ID.
4. T1 score all found repositories using metadata and discovery text.
5. Select an internal T2 pool (default 25, adjustable); this pool is not shown to users.
6. T2 fetches README content and evaluates capability mentions, language and license preferences.
7. Deduplicate near-identical forks and return at most ten candidates.
8. User selects candidates; T3 statically inspects repository tree, manifests, CI and test indicators.

T2 mentions are not implementation proof. T3 currently inspects metadata and file inventory; it does not execute code or claim security certification.

## Ranking

Initial weights: functional-fit 40%, maintenance 15%, maturity 15%, documentation 10%, community 10%, security 5%, deployment suitability 5%. Metadata-only unknowns use neutral/low-confidence placeholders rather than claims. License allowlists apply a penalty; production workflows should upgrade this to an explicit hard constraint when requested.

Scores include evidence-coverage and confidence indicators. They should be calibrated against a manually curated relevance benchmark before being used for consequential decisions.

## AI providers

The `AIProvider` interface separates generation and embedding operations. Initial OpenAI-compatible adapter supports OpenAI, Gemini's OpenAI-compatible endpoint, NVIDIA NIM/API Catalog endpoints, OpenRouter-compatible endpoints, and Ollama's OpenAI-compatible local endpoint. Provider availability/configuration is determined from credentials. Embeddings must be configured separately for the selected provider/model; do not assume all models support embedding or JSON response mode.

Remote fallback is disabled by default to avoid unexpected charges and data egress. Configure `AI_ALLOW_REMOTE_FALLBACK=true` only after deciding that behaviour is acceptable.

## Persistence status

SQLAlchemy models describe repository, snapshots, search sessions, evaluations and solutions. This initial build has not yet wired every endpoint to database persistence or generated Alembic migrations. Search is currently request/response and runs inline; the Celery worker foundation is present but not yet used by the API. Treat this release as an early MVP scaffold, not a production-ready SaaS.

## Security boundaries

- Public GitHub repository endpoints only.
- No private repository authorization flow.
- Repository text is untrusted prompt input.
- No arbitrary repository code execution.
- T3 is static inspection only.
- Secrets belong in environment variables or deployment secret stores, never source control.
- Put database/Redis behind private networking in production; do not expose ports publicly.