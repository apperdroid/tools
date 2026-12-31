from datetime import datetime
from math import log1p


def clamp(value: float) -> float:
    return max(0.0, min(100.0, value))


def age_days(iso_date: str | None) -> float | None:
    if not iso_date:
        return None
    try:
        value = datetime.fromisoformat(iso_date)
        now = datetime.now(value.tzinfo) if value.tzinfo else datetime.now()
        return max(0.0, (now - value).total_seconds() / 86400)
    except ValueError:
        return None


def maintenance_score(pushed_at: str | None, archived: bool = False) -> float:
    if archived: return 0.0
    age = age_days(pushed_at)
    if age is None: return 35.0
    if age <= 30: return 100.0
    if age <= 90: return 90.0
    if age <= 180: return 78.0
    if age <= 365: return 62.0
    if age <= 730: return 40.0
    return 20.0


def community_score(stars: int, forks: int, contributors: int | None = None) -> float:
    base = min(85.0, log1p(max(stars, 0)) * 9.0 + log1p(max(forks, 0)) * 3.0)
    if contributors is not None: base += min(15.0, log1p(max(contributors, 0)) * 3.0)
    return clamp(base)


def score_repository(repo: dict, query_terms: list[str]) -> dict:
    haystack = " ".join([repo.get("name", ""), repo.get("full_name", ""),
                         repo.get("description") or "", " ".join(repo.get("topics", []))]).lower()
    terms = [t.lower().strip() for t in query_terms if t.strip()]
    matched = [t for t in terms if t in haystack]
    functional = 20.0 if not terms else clamp(100 * len(matched) / len(terms))
    maintenance = maintenance_score(repo.get("pushed_at"), repo.get("archived", False))
    maturity = 45.0 + (15 if repo.get("license", {}).get("spdx_id") else 0)
    maturity += 10 if repo.get("has_issues") else 0
    maturity += 10 if repo.get("has_wiki") else 0
    maturity += 10 if repo.get("default_branch") else 0
    maturity += 10 if repo.get("stargazers_count", 0) > 10 else 0
    documentation = 65.0 if repo.get("description") else 30.0
    community = community_score(repo.get("stargazers_count", 0), repo.get("forks_count", 0))
    dimensions = {"functional_fit": functional, "maintenance": maintenance,
                  "maturity": clamp(maturity), "documentation": documentation,
                  "community": community, "security": 50.0, "deployment": 50.0}
    weights = {"functional_fit": .40, "maintenance": .15, "maturity": .15,
               "documentation": .10, "community": .10, "security": .05, "deployment": .05}
    score = sum(dimensions[k] * weights[k] for k in weights)
    coverage = 35.0 if repo.get("description") else 15.0
    coverage += 10 if repo.get("license", {}).get("spdx_id") else 0
    coverage += 15 if repo.get("pushed_at") else 0
    coverage += 10 if repo.get("topics") else 0
    return {"score": round(score, 2), "dimensions": {k: round(v, 1) for k, v in dimensions.items()},
            "matched_terms": matched, "evidence_coverage": min(coverage, 100),
            "confidence": "low" if coverage < 50 else "medium",
            "warnings": ["Preliminary metadata score; functionality is not verified from source code."]}