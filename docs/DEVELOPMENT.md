# Developer guide

## Local Python development

```bash
cd OpensourceSolFinder
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
# Set DATABASE_URL / REDIS_URL if running dependencies locally.
uvicorn app.main:app --app-dir backend --reload --port 8000
```

## Local frontend development

```bash
cd OpensourceSolFinder/frontend
npm install
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000 npm run dev
```

## Tests and lint

```bash
cd OpensourceSolFinder
pytest
ruff check backend
```

## API docs

With API running, visit `/docs` for interactive OpenAPI. Main routes: `/health`, `/api/v1/providers`, `/api/v1/search`, `/api/v1/search/requirements`, `/api/v1/selection`, `/api/v1/analyze/deep`, `/api/v1/solutions`, `/api/v1/ai/generate`.

## Contribution rules

- Keep code in this directory; do not add project-specific files to the shared repository root.
- Add tests for scoring, requirement parsing, provider selection and shortlist boundaries.
- Do not add secrets or execute untrusted repository code.
- Keep README/T2 claims labelled as mentions until source-level evidence exists.
- Keep manual candidate selection capped at ten.
- Update `DECISIONS.md` when a design choice changes and `IMPLEMENTATION_STATUS.md` when scope changes.