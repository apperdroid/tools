# Autonomous Decision Log

This log records decisions made without interrupting the owner for routine choices. Entries state rationale and revisit conditions.

| ID | Decision | Rationale | Revisit when |
|---|---|---|---|
| D-001 | Keep all files under `OpensourceSolFinder/` | Parent repository is shared by multiple tools; isolation prevents collisions. | Never, unless owner explicitly relocates project. |
| D-002 | Use branch `feat/opensource-sol-finder` | Avoid writing directly to shared `main`; keep review/rollback possible. | Merge after review and CI success. |
| D-003 | Use modular monolith plus worker foundation | Early product benefits from simpler deployment; boundaries remain explicit. | Independent scaling/team ownership justifies service extraction. |
| D-004 | Public GitHub repositories only | Matches scope; no private repository token scopes or auth flows required. | Owner changes scope. |
| D-005 | Deduplicate by GitHub numeric repository ID | Names and owners can change; IDs are stable. | Never. |
| D-006 | T1 all discovered; T2 internal pool default 25; user shortlist max 10; T3 only after manual selection | Preserve quality while limiting manual review. T2 internal pool may exceed ten; interface and API enforce ten maximum. | Benchmark shows different pool improves recall/precision. |
| D-007 | T1/T2 scores are preliminary and evidence-qualified | README keyword mentions do not demonstrate implementation. | Replace with evaluated source-level signals and benchmark calibration. |
| D-008 | OpenAI-compatible provider adapter for OpenAI/Gemini/NVIDIA/OpenRouter/Ollama | Most hosted providers expose compatible chat completion APIs; reduces adapter duplication. | Provider-specific capability gaps require dedicated adapter. |
| D-009 | Gemini direct endpoint uses Google Generative Language OpenAI compatibility endpoint | Avoids bespoke request implementation while retaining direct Google API key integration. | Google deprecates/changes compatibility surface. |
| D-010 | NVIDIA endpoint/configuration is user-configurable | NVIDIA model IDs and hosted endpoints vary; avoid hardcoded assumptions about free access. | Provider catalog stabilizes and owner selects a standard. |
| D-011 | Ollama is optional local provider; Qwen3 4B default placeholder | Local inference can avoid per-token API charges, but requires hardware/model storage. | Hardware is insufficient or quality benchmark favours another model. |
| D-012 | Remote fallback disabled by default | Prevent unexpected charges and unintended data transfer to a different provider. | Owner expressly opts in. |
| D-013 | Embeddings are an independent configurable capability | Chat models and embedding models are not interchangeable; dimensions must match stored vectors. | Dedicated embedding service is chosen. |
| D-014 | PostgreSQL is system of record; pgvector planned | Reduce operational burden and keep relational/vector data together. | Corpus scale or retrieval requirements justify separate vector service. |
| D-015 | Docker Compose is default self-hosting packaging | Simplest reliable route for a single Ubuntu ARM64 VM. | Multi-node production scaling required. |
| D-016 | Cloudflare is edge/frontend/DNS/WAF; API and analysis workers remain on container host initially | Python, PostgreSQL, Redis, long jobs and local models do not map to Workers-only runtime without redesign. | Rewrite API in Workers-compatible runtime or adopt Cloudflare Containers/managed services. |
| D-017 | Never execute repository code in analysis workers | Public repositories are untrusted and can contain malicious build scripts. | Only an isolated, disposable, network-restricted sandbox is introduced. |
| D-018 | No default API secrets, hostnames, paths or credentials committed | Each installation must supply environment-specific values. | Never. |
| D-019 | SQLAlchemy async models included; full persistence/migrations deferred and disclosed | Establish data model first without overstating completion. | Prior to multi-user or durable SaaS release. |
| D-020 | Search currently executes inline; Celery is a foundation only | Fastest vertical slice for first demonstration. | Before large searches, higher concurrency or user-facing job progress. |

## Provider/free-tier policy

No hosted model provider is guaranteed to remain free or offer a particular quota. Google AI Studio, NVIDIA API Catalog/NIM and aggregators may vary by region, model, account, promotion, rate limit and policy. Configure credentials and exact model IDs in environment. The UI must treat a provider as configured, not as guaranteed free. Prefer direct Google/NVIDIA integrations where terms or data handling matter; aggregator is optional convenience.

## Cloudflare design decision

The platform has a traditional API and worker architecture. Cloudflare Pages/Workers can front the UI, provide DNS, TLS, WAF, caching and routing. Do not place PostgreSQL, Redis, long-running source analysis or Ollama on standard Workers. The supported first deployment is Cloudflare edge + Oracle VM (or another container host) for API/workers/database. Cloudflare D1/R2/Queues can be evaluated later behind persistence/queue interfaces.