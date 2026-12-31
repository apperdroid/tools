# OpenSource Solution Finder

An evidence-backed discovery platform for public GitHub projects and multi-project open-source solutions.

**Status:** v0.1 developer preview. Not production-ready SaaS. See [implementation status](docs/IMPLEMENTATION_STATUS.md) and [operations / limitations](docs/OPERATIONS.md).

## Quick start

From the repository root:

```bash
cp .env.example .env
# Edit .env: set a strong SECRET_KEY and POSTGRES_PASSWORD.
docker compose up -d --build
```

- Frontend: http://localhost:3000
- API health: http://localhost:8000/health

Do not expose the application directly to the public internet before adding authentication, rate limiting and the production hardening described in the operations guide.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Configuration](docs/CONFIGURATION.md)
- [Development](docs/DEVELOPMENT.md)
- [Operations and limitations](docs/OPERATIONS.md)
- [Ubuntu ARM64 deployment](docs/SETUP_UBUNTU_ARM64.md)
- [Cloudflare setup](docs/SETUP_CLOUDFLARE.md)

## Current limitations

- No user authentication.
- Search orchestration is synchronous; Celery is only a foundation.
- Database models exist, but full result persistence is not wired.
- T2 screens README content using keyword/capability matching.
- T3 performs static metadata inspection only; repository code is not executed.
- No vulnerability scanning or SBOM generation is claimed.
