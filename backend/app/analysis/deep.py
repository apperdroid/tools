from app.core.config import settings
from app.discovery.github import GitHubClient


class DeepAnalyzer:
    """T3 inspection of explicitly selected repositories. Never executes repository code."""
    def __init__(self, github: GitHubClient | None = None):
        self.github = github or GitHubClient()

    async def analyze(self, full_name: str) -> dict:
        repo = await self.github.get_repository(full_name)
        readme = await self.github.get_readme(full_name)
        languages = await self.github.get_languages(full_name)
        # GitHub API tree metadata is inspected; source files are not executed.
        import httpx
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        if settings.github_token:
            headers["Authorization"] = f"Bearer {settings.github_token}"
        async with httpx.AsyncClient(timeout=settings.github_request_timeout_seconds) as client:
            response = await client.get(
                f"{settings.github_api_base}/repos/{full_name}/git/trees/{repo['default_branch']}",
                params={"recursive": "1"}, headers=headers)
            response.raise_for_status()
            tree = response.json().get("tree", [])
        paths = [entry.get("path", "") for entry in tree if entry.get("type") == "blob"]
        manifests = [p for p in paths if p.split("/")[-1].lower() in {
            "pyproject.toml", "requirements.txt", "poetry.lock", "package.json", "pnpm-lock.yaml",
            "go.mod", "cargo.toml", "dockerfile", "docker-compose.yml", "compose.yaml",
            "makefile", "justfile", "pom.xml", "build.gradle", "gemfile", "license", "license.md"}]
        signals = {
            "tests_present": any("test" in p.lower() or "spec" in p.lower() for p in paths),
            "ci_present": any(p.startswith(".github/workflows/") for p in paths),
            "docker_present": any(p.lower().endswith(("dockerfile", "docker-compose.yml", "compose.yaml")) for p in paths),
            "license_file_present": any(p.lower().split("/")[-1].startswith("license") for p in paths),
        }
        return {"repository": repo, "languages": languages, "readme_excerpt": readme[:12000],
                "file_count": len(paths), "manifest_paths": manifests[:100], "signals": signals,
                "tree_truncated": any(e.get("truncated") for e in [response.json()]),
                "security_note": "Static metadata inspection only; no code execution or vulnerability scan performed."}