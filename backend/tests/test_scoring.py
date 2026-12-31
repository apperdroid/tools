from app.analysis.scoring import community_score, maintenance_score, score_repository


def test_archived_repository_has_zero_maintenance():
    assert maintenance_score("2026-01-01T00:00:00Z", archived=True) == 0


def test_community_score_is_bounded():
    assert 0 <= community_score(0, 0) <= 100
    assert community_score(100000, 10000) <= 100


def test_score_explains_preliminary_limitations():
    repo = {"name":"crawler", "full_name":"org/crawler", "description":"web crawler",
            "topics":["scraping"], "pushed_at":"2026-12-01T00:00:00Z", "stargazers_count":100,
            "forks_count":10, "license":{"spdx_id":"MIT"}, "archived":False,
            "has_issues":True, "has_wiki":True, "default_branch":"main"}
    result = score_repository(repo, ["web crawler"])
    assert result["score"] > 0
    assert result["warnings"]