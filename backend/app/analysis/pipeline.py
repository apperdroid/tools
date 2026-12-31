from app.analysis.scoring import score_repository
from app.core.config import settings
from app.discovery.github import GitHubClient
from app.discovery.requirements import SearchRequirements


class DiscoveryPipeline:
    def __init__(self, github: GitHubClient | None = None):
        self.github = github or GitHubClient()

    async def run(self, requirements: SearchRequirements, *, result_limit: int = 20,
                  shortlist_limit: int = 10) -> dict:
        concepts = requirements.search_concepts or [requirements.problem]
        queries = list(dict.fromkeys([c for c in concepts if c]))[:8]
        found: dict[int, dict] = {}
        errors: list[str] = []
        for query in queries:
            q = query + (" archived:false" if requirements.exclude_archived else "")
            try:
                items = await self.github.search_repositories(q, per_page=min(100, settings.t1_max_candidates))
                for item in items:
                    found[item["id"]] = item
            except (httpx.HTTPError, KeyError, ValueError) as exc:
                errors.append(f"GitHub query failed ({query[:80]}): {type(exc).__name__}")
        candidates = list(found.values())
        for repo in candidates:
            repo["ossf_t1"] = score_repository(repo, concepts + requirements.required_capabilities)
        t1_ranked = sorted(candidates, key=lambda r: r["ossf_t1"]["score"], reverse=True)
        t1_ranked = t1_ranked[:settings.t1_max_candidates]
        # T2 is machine-only; its internal pool is not shown for manual selection.
        t2_pool = t1_ranked[:max(10, min(settings.t2_candidate_pool, len(t1_ranked)))]
        detailed: list[dict] = []
        for repo in t2_pool:
            detail = dict(repo)
            try:
                full_name = repo.get("full_name") or repo.get("name")
                readme = await self.github.get_readme(full_name)
                text = (readme + " " + (repo.get("description") or "")).lower()
                required = requirements.required_capabilities
                preferred = requirements.preferred_capabilities
                verified_terms = [term for term in required if term.lower() in text]
                preferred_terms = [term for term in preferred if term.lower() in text]
                required_score = 100.0 if not required else 100.0 * len(verified_terms) / len(required)
                preferred_score = 100.0 if not preferred else 100.0 * len(preferred_terms) / len(preferred)
                refined = 0.70 * repo["ossf_t1"]["score"] + 0.25 * required_score + 0.05 * preferred_score
                if requirements.preferred_languages and repo.get("language") in requirements.preferred_languages:
                    refined += 3
                if requirements.license_allowlist and (repo.get("license") or {}).get("spdx_id") not in requirements.license_allowlist:
                    refined -= 20
                detail["ossf_t2"] = {"score": round(max(0, min(100, refined)), 2),
                    "required_mentions": verified_terms, "preferred_mentions": preferred_terms,
                    "readme_available": bool(readme), "readme_excerpt": readme[:5000],
                    "evidence_type": "README text mention; implementation not yet verified",
                    "warnings": [] if readme else ["README unavailable"]}
            except (httpx.HTTPError, KeyError, ValueError) as exc:
                detail["ossf_t2"] = {"score": repo["ossf_t1"]["score"] * 0.75,
                    "error": type(exc).__name__, "warnings": ["T2 detail collection failed"]}
            detailed.append(detail)
        detailed.sort(key=lambda r: r["ossf_t2"]["score"], reverse=True)
        selected: list[dict] = []
        seen_roots: set[str] = set()
        for repo in detailed:
            root = (repo.get("parent") or {}).get("full_name") or repo.get("full_name", "")
            if root in seen_roots:
                continue
            seen_roots.add(root)
            selected.append(repo)
            if len(selected) >= min(shortlist_limit, 10):
                break
        return {"total_discovered": len(candidates), "t1_analysed": len(t1_ranked),
            "t2_analysed": len(detailed), "manual_shortlist_limit": min(shortlist_limit, 10),
            "results": selected[:10], "errors": errors,
            "pipeline_notes": ["T1: metadata-only screening", "T2: README and capability-mention screening",
                "T2 candidate pool is internal and may exceed 10", "Manual shortlist is capped at 10",
                "T3 runs only after explicit selection"]}


import httpx