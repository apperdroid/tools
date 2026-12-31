# Operations and maintenance

## Secrets

- Keep `.env` out of Git. Use Docker secrets or the cloud provider secret manager for production.
- Rotate GitHub and model provider keys periodically and immediately after suspected exposure.
- Use a least-privilege GitHub token limited to public repository metadata/read operations.
- Disable remote provider fallback unless intentionally configured.

## Resource sizing

- PostgreSQL and Redis need persistent volumes and memory headroom.
- Repository search can fan out GitHub API requests; configure bounded concurrency and backoff before increasing traffic.
- Ollama model memory varies significantly by parameter count and quantization. Treat the 4B model default as a starting configuration, not a hardware guarantee.
- ARM64 container image availability must be verified for all production images.

## Monitoring

Monitor API latency/error rate, GitHub 403/429 responses, provider failures, queue depth, worker restarts, database disk usage and model spend. Do not log tokens, credentials or full user prompts by default. Add request IDs to logs.

## Troubleshooting

- GitHub 403/429: check token, rate-limit response headers, query count, and backoff.
- Provider missing: check the matching API key, model ID and base URL; inspect `/api/v1/providers`.
- Gemini/NVIDIA model not found: provider model catalogue changes; update model name and verify account access.
- CORS: ensure `CORS_ORIGINS` exactly matches frontend origin and rebuild if `NEXT_PUBLIC_API_BASE_URL` changed.
- PostgreSQL connection: check compose service health and internal hostname/credentials.
- ARM64 pull failure: verify image manifests support `linux/arm64`; select a compatible tag.

## Security response

If a repository is malicious or prompt-injects, treat all repository content as data and ignore embedded instructions. Do not run its setup scripts. T3 performs static metadata analysis only. If code execution is added later, use ephemeral sandboxing, no secrets, network deny-by-default, CPU/memory/time limits and full teardown.

## Current release limitations

- API does not yet require user authentication.
- Database models exist, but endpoints currently return request-scoped analysis and do not persist every result.
- Celery integration is a foundation, not yet used for search dispatch.
- Search orchestration is synchronous; production workloads need async jobs, progress updates and pagination.
- AI adapters support chat generation; embeddings require a separately verified adapter/model path.
- Solution architecture generator is a preliminary capability-to-README matching heuristic, not integration validation.
- No vulnerability scanner/SBOM generation is claimed.

These gaps must be closed before multi-tenant public SaaS launch.