# Oracle Cloud Ubuntu ARM64 deployment

This guide targets an Ubuntu 22.04/24.04 ARM64 Compute instance. Use a VM with sufficient RAM and disk for PostgreSQL, Redis, API, UI and background workers. Local LLM hosting can require substantially more RAM/storage; start with remote hosted inference or a small quantized model.

## 1. Prepare the VM

SSH to the VM as a sudo-capable administrator. Replace placeholders such as `<VM_PUBLIC_IP>`, `<DOMAIN>` and `<INSTALL_DIR>`.

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y ca-certificates curl git ufw jq
# Install Docker Engine and Compose plugin using Docker's official Ubuntu instructions:
# https://docs.docker.com/engine/install/ubuntu/
sudo usermod -aG docker "$USER"
# Log out and back in so the docker group membership applies.
docker version && docker compose version
```

Do not expose PostgreSQL (5432), Redis (6379) or Ollama (11434) to the public internet. In Oracle Cloud, configure both the instance firewall and the VCN security list/NSG to permit only SSH (restricted to your IP), HTTP and HTTPS. Keep provider/API credentials out of shell history.

## 2. Clone and configure

```bash
sudo mkdir -p <INSTALL_DIR>
sudo chown "$USER":"$USER" <INSTALL_DIR>
cd <INSTALL_DIR>
git clone git@github.com:apperdroid/tools.git .
cd OpensourceSolFinder
cp .env.example .env
nano .env
```

If using HTTPS instead of SSH, use GitHub's recommended credential manager; do not embed a personal access token in the clone URL.

Set a strong `SECRET_KEY`, `POSTGRES_PASSWORD`, provider API keys, model IDs and `CORS_ORIGINS=https://<DOMAIN>`. In Compose, set the same database password in the shell environment (or use a secrets solution):

```bash
export POSTGRES_PASSWORD='REPLACE_WITH_LONG_RANDOM_VALUE'
docker compose up -d --build
```

The API health check is `http://127.0.0.1:8000/health`; UI is `http://127.0.0.1:3000`. For a real deployment, do not expose these ports directly to the internet; put a reverse proxy/Cloudflare Tunnel in front, and configure API CORS to the actual frontend origin.

## 3. Optional local Ollama

Enable the profile:

```bash
docker compose --profile local-ai up -d ollama
# Pull a model sized for the VM; model choice and quantization depend on available RAM.
docker compose exec ollama ollama pull qwen3:4b
docker compose exec ollama ollama pull nomic-embed-text
```

Configure the API's `OLLAMA_BASE_URL=http://ollama:11434/v1`. The default Compose file keeps the Ollama port bound to loopback on the host. A small ARM VM may be too constrained for local inference; using a hosted Gemini or NVIDIA API may be more practical.

## 4. Reverse proxy and TLS

Use Cloudflare Tunnel (recommended where inbound ports should remain closed) or Caddy/Nginx with TLS. If you use a reverse proxy, route `/` to the frontend container and `/api/` plus `/health` to the API container. Set `API_BASE_URL` and build-time `NEXT_PUBLIC_API_BASE_URL` to the public API URL. Rebuild the frontend after changing the `NEXT_PUBLIC_` value.

## 5. Updates

```bash
cd <INSTALL_DIR>
git fetch origin
git checkout feat/opensource-sol-finder   # or the approved deployment branch
 git pull --ff-only
docker compose up -d --build
```

Review `DECISIONS.md` and release notes before deploying. Back up first.

## 6. Backup and restore

```bash
mkdir -p ./backups
# Backup PostgreSQL (run from the project directory):
docker compose exec -T postgres pg_dump -U ossf -d ossf -Fc > ./backups/ossf-$(date +%F).dump
# Restore into an empty database:
cat ./backups/<BACKUP_FILE>.dump | docker compose exec -T postgres pg_restore -U ossf -d ossf --clean --if-exists
```

Also back up object storage (if enabled), `.env` using a secure secret-management process, and Ollama model volumes if retaining local model downloads. Store backups off the VM and encrypt them.

## 7. Operations

```bash
docker compose ps
docker compose logs -f api worker
docker compose logs -f frontend
docker compose restart api worker
```

The current worker is only a foundation health task; discovery API calls still run inline. Do not expose the app as a high-volume public service until persistent job scheduling, authentication, rate limiting and tenant isolation are completed.