import httpx

from app.core.config import settings


class GitHubClient:
    """Read-only GitHub client. This application searches public repositories only."""
    def __init__(self):
        self.headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        if settings.github_token:
            self.headers["Authorization"] = f"Bearer {settings.github_token}"

    async def search_repositories(self, query: str, *, per_page: int = 30, page: int = 1,
                                  sort: str = "best-match") -> list[dict]:
        params = {"q": query, "per_page": min(max(per_page, 1), 100), "page": max(page, 1)}
        if sort != "best-match":
            params["sort"] = sort
        async with httpx.AsyncClient(timeout=settings.github_request_timeout_seconds) as client:
            response = await client.get(f"{settings.github_api_base}/search/repositories",
                                        params=params, headers=self.headers)
            response.raise_for_status()
            data = response.json()
        return data.get("items", [])

    async def get_repository(self, full_name: str) -> dict:
        async with httpx.AsyncClient(timeout=settings.github_request_timeout_seconds) as client:
            response = await client.get(f"{settings.github_api_base}/repos/{full_name}", headers=self.headers)
            response.raise_for_status()
            return response.json()

    async def get_readme(self, full_name: str) -> str:
        headers = {**self.headers, "Accept": "application/vnd.github.raw+json"}
        async with httpx.AsyncClient(timeout=settings.github_request_timeout_seconds) as client:
            response = await client.get(f"{settings.github_api_base}/repos/{full_name}/readme", headers=headers)
            if response.status_code == 404:
                return ""
            response.raise_for_status()
            return response.text[:settings.document_max_bytes]

    async def get_languages(self, full_name: str) -> dict:
        async with httpx.AsyncClient(timeout=settings.github_request_timeout_seconds) as client:
            response = await client.get(f"{settings.github_api_base}/repos/{full_name}/languages", headers=self.headers)
            response.raise_for_status()
            return response.json()