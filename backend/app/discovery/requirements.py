from pydantic import BaseModel, Field


class SearchRequirements(BaseModel):
    problem: str
    search_concepts: list[str] = Field(default_factory=list)
    required_capabilities: list[str] = Field(default_factory=list)
    preferred_capabilities: list[str] = Field(default_factory=list)
    preferred_languages: list[str] = Field(default_factory=list)
    deployment: str | None = None
    license_allowlist: list[str] = Field(default_factory=list)
    exclude_archived: bool = True
    priority: dict[str, float] = Field(default_factory=lambda: {
        "functional_fit": 40, "maintenance": 15, "maturity": 15,
        "documentation": 10, "community": 10, "security": 5, "deployment": 5
    })


class SearchRequest(BaseModel):
    query: str = Field(min_length=5, max_length=4000)
    mode: str = Field(default="project", pattern="^(project|solution)$")
    preferred_languages: list[str] = Field(default_factory=list)
    license_allowlist: list[str] = Field(default_factory=list)
    result_limit: int = Field(default=20, ge=1, le=100)
    manual_shortlist_limit: int = Field(default=10, ge=1, le=10)
    analysis_depth: str = Field(default="balanced", pattern="^(fast|balanced|deep)$")


def basic_requirement_parse(query: str, languages: list[str] | None = None,
                            licenses: list[str] | None = None) -> SearchRequirements:
    """Deterministic fallback so search remains useful without an LLM."""
    return SearchRequirements(problem=query, search_concepts=[query],
                               preferred_languages=languages or [], license_allowlist=licenses or [])