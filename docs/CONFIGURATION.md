# Configuration guide

Copy `.env.example` to `.env`. Replace placeholders before exposing the application to any network.

## Required settings

- `SECRET_KEY`: generate with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- `POSTGRES_PASSWORD`: set in the shell/secret manager; use a long random value.
- `DATABASE_URL`, `REDIS_URL`: use the compose service names in Docker; use private service hostnames in cloud deployments.
- `CORS_ORIGINS`: exact frontend origin(s), comma-separated. Do not use `*` with credentials.

## GitHub

`GITHUB_TOKEN` is optional for public repository search. A fine-grained token with minimal public-read permissions can improve rate limits. Do not grant repository write access. The product does not read private repositories. `GITHUB_API_BASE` defaults to the official public API.

## AI provider credentials

Only configure the providers you plan to use:

- `OPENAI_API_KEY`, `OPENAI_MODEL` – OpenAI Platform project key/model.
- `GOOGLE_API_KEY`, `GEMINI_MODEL` – Google AI Studio / Gemini API key/model. Verify region, model access and current free quota in Google AI Studio/official Gemini pricing and rate-limit docs.
- `NVIDIA_API_KEY`, `NVIDIA_BASE_URL`, `NVIDIA_MODEL` – NVIDIA API Catalog / NIM hosted inference credentials, endpoint and model ID. NVIDIA hosted-model availability and quotas vary by model/account.
- `OPENROUTER_API_KEY`, `OPENROUTER_BASE_URL`, `OPENROUTER_MODEL` – optional OpenRouter-compatible aggregator configuration. Free models can be rotated, rate-limited or removed; verify current model terms.
- `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `OLLAMA_EMBEDDING_MODEL` – local model service. Compose profile exposes Ollama only on loopback by default.

The default Gemini model setting is a starting placeholder, not a promise that the model remains available or free. Check provider consoles and update model IDs. For commercial use, review each provider's terms and model licence. Do not send confidential repository data or user information to an aggregator without an explicit data handling decision.

## Routing and cost control

`AI_DEFAULT_PROVIDER` selects the default. `AI_FALLBACK_PROVIDER` is the designated fallback. `AI_ALLOW_REMOTE_FALLBACK=false` prevents unexpected switching to another hosted service and unexpected charges/data egress. Set it true only if an administrator accepts that trade-off.

Generation and embedding support are separate capabilities. The included OpenAI-compatible adapter implements the chat endpoint. Configure/test embeddings separately before enabling persistent semantic indexing; embedding model and vector dimensions must be consistent.

## Discovery thresholds

- `T1_MAX_CANDIDATES`: maximum candidates retained for T1 ranking.
- `T2_CANDIDATE_POOL`: internal machine-reviewed pool; not visible to the user.
- `MANUAL_SHORTLIST_LIMIT`: hard cap enforced by request schema and response logic; cannot exceed 10.
- `T1_TO_T2_MIN_SCORE`, `T2_TO_T3_MIN_SCORE`: reserved configuration for future threshold logic; current pipeline uses ranked top pool and user selection for T3.
- `DOCUMENT_MAX_BYTES`: limits readme content returned to the application.

## Paths and domains

No environment-specific file paths, hostnames, email addresses, API keys or certificates are assumed. Configure DNS, Cloudflare zone, VM paths, TLS certificate and reverse-proxy hostnames in deployment-specific files or secret stores. Keep `.env` out of version control.