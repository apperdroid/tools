from app.analysis.pipeline import DiscoveryPipeline
from app.discovery.requirements import SearchRequirements


class SolutionArchitect:
    """Capability decomposition and candidate assembly; integrations remain explicitly qualified."""
    def __init__(self, pipeline: DiscoveryPipeline | None = None):
        self.pipeline = pipeline or DiscoveryPipeline()

    async def generate(self, requirements: SearchRequirements) -> dict:
        discovery = await self.pipeline.run(requirements, result_limit=50, shortlist_limit=10)
        slots = requirements.required_capabilities or [requirements.problem]
        components = []
        uncovered = []
        for capability in slots:
            cap = capability.lower()
            best = None
            for repo in discovery["results"]:
                evidence = repo.get("ossf_t2", {})
                text = (repo.get("description") or "").lower() + " " + evidence.get("readme_excerpt", "").lower()
                if cap in text and (best is None or evidence.get("score", 0) > best["score"]):
                    best = {"repository": repo, "score": evidence.get("score", 0)}
            if best:
                components.append({"capability": capability, "repository": best["repository"].get("full_name"),
                                   "role": capability, "selection_score": best["score"],
                                   "integration_status": "unverified_candidate"})
            else:
                uncovered.append(capability)
        return {"components": components, "uncovered_capabilities": uncovered,
                "coverage": round(100 * len(components) / max(1, len(slots)), 1),
                "validation": {"status": "candidate_architecture_not_validated",
                               "note": "README mentions are not proof of runtime compatibility. Validate integration in a sandbox before production."},
                "discovery": discovery}