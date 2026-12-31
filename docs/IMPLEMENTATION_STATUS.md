# Implementation status – initial scaffold

## Implemented in this repository version

- Project isolated under `OpensourceSolFinder/`.
- FastAPI backend and Next.js frontend.
- Public GitHub repository search, repository metadata, README and language retrieval.
- Deterministic requirements fallback.
- T1 preliminary metadata scoring and T2 README capability mention checks.
- User-facing shortlist maximum enforced at 10 in request validation, pipeline and selection endpoint.
- T3 static repository tree/manifests/tests/CI signals for manually selected repositories.
- OpenAI-compatible chat adapters for OpenAI, Gemini endpoint, NVIDIA endpoint, OpenRouter and Ollama.
- Provider router with explicit remote fallback opt-in.
- SQLAlchemy model baseline.
- Docker Compose with Postgres/pgvector, Redis, API, worker foundation, frontend and optional Ollama.
- Initial documentation and unit tests.

## Not complete / not production ready

- Persistent search/evaluation writes and Alembic migrations.
- Celery async search dispatch, job polling/progress and robust retries.
- LLM requirement extraction integrated into `/search` (current parser is deterministic).
- Actual semantic embedding generation/index/retrieval (pgvector-ready schema is not wired).
- Comprehensive T2 documentation crawl and structured LLM capability extraction (current T2 uses README mention checks).
- T3 deeper source files, dependency vulnerability/SBOM and sandbox validation.
- Solution composition beyond an initial README-term capability candidate mapping.
- User authentication, tenant isolation and authorization.
- Production rate limits, audit logging, quotas and billing.
- Full Cloudflare Pages static-export validation; current documented deployment uses Cloudflare edge/Tunnel to the VM.
- CI pipeline, end-to-end tests and production security review.

Treat version 0.1.0 as a developer preview. Do not expose anonymously to the public internet or use its scores as sole basis for selecting software until the limitations above are addressed.