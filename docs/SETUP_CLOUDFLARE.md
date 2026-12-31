# Cloudflare deployment

## Recommended first deployment topology

Use Cloudflare for the public edge and frontend delivery, and use the Oracle Cloud Ubuntu ARM64 VM (or another container host) for the Python API, PostgreSQL, Redis and analysis workers. This gives the application Cloudflare DNS, TLS, WAF, caching and optional Access/Tunnel without forcing Python dependencies, long-running analysis, PostgreSQL or local model inference into the Workers runtime.

```text
Browser
  | HTTPS / DNS / WAF
Cloudflare
  |-- Pages (Next.js static export only if the frontend is adapted for static export)
  |-- or proxied DNS + Tunnel to frontend container (current Next.js server build)
  |
Cloudflare Tunnel / HTTPS origin
  |
Oracle Cloud Ubuntu ARM64 VM
  |-- Next.js frontend :3000
  |-- FastAPI API :8000
  |-- Celery worker
  |-- PostgreSQL + pgvector (private)
  |-- Redis (private)
  |-- optional Ollama (loopback/private only)
```

## Option A – Cloudflare DNS + Tunnel (recommended)

1. Add your domain to Cloudflare and update nameservers at the registrar.
2. Create a Cloudflare Tunnel and install `cloudflared` on the Oracle VM using the official guide: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/get-started/create-remote-tunnel/.
3. Configure a tunnel public hostname such as `<APP_DOMAIN>` pointing to `http://localhost:3000` (frontend).
4. Route the API subdomain `<API_DOMAIN>` to `http://localhost:8000` (API), or add a path-based origin route if you operate a reverse proxy.
5. Set `CORS_ORIGINS=https://<APP_DOMAIN>` and frontend `NEXT_PUBLIC_API_BASE_URL=https://<API_DOMAIN>`; rebuild the frontend image.
6. Create WAF/rate-limit rules for search endpoints and protect administrative routes. Do not cache authenticated or dynamic API responses at the edge.
7. Use Cloudflare Access for private admin endpoints where appropriate.

The origin ports can remain closed to the public internet; the Tunnel makes outbound connections to Cloudflare. Keep database and Redis bound to the private Docker network.

## Option B – Cloudflare Pages frontend

The current Next.js application uses client-side interactivity and can be adapted to static export. It currently runs with Next.js server output, so deploy it to Pages only after validating static export compatibility and removing server-only frontend features. Build command: `npm run build`; output directory: `out` after configuring `output: "export"` in Next.js. Set `NEXT_PUBLIC_API_BASE_URL` to the public API hostname in Pages environment variables. Keep FastAPI, workers and data services on the VM/container host.

## Workers-only caveat

Do not assume the current Python FastAPI/Celery/PostgreSQL stack can be deployed unchanged as a Worker. Standard Workers use a different runtime and execution model. Replacing backend functions with Workers would require a separate TypeScript/Workers backend and Cloudflare-compatible data/queue services (for example D1, R2, Queues/Workflows), with explicit migrations and limits review. Long-running source analysis and Ollama remain on a container host.

## Configuration placeholders

- `<APP_DOMAIN>`: frontend hostname, for example `finder.example.com`.
- `<API_DOMAIN>`: API hostname, for example `api-finder.example.com`.
- Cloudflare account/zone IDs and Tunnel token: store in Cloudflare dashboard/secret manager, never in Git.
- `NEXT_PUBLIC_API_BASE_URL`: public API URL (not a secret).
- `CORS_ORIGINS`: exact frontend URL.

## Verification

- `https://<API_DOMAIN>/health` returns `{"status":"ok",...}`.
- Frontend can call `POST https://<API_DOMAIN>/api/v1/search`.
- Browser devtools show no CORS errors.
- Public network scans do not expose 5432, 6379 or 11434.
- Cloudflare WAF and rate limiting are active before opening anonymous access.