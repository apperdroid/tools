import pytest
from app.discovery.requirements import SearchRequest, basic_requirement_parse
from pydantic import ValidationError


def test_manual_shortlist_cannot_exceed_ten():
    with pytest.raises(ValidationError):
        SearchRequest(query="Find web crawler", manual_shortlist_limit=11)


def test_modes_are_restricted():
    with pytest.raises(ValidationError):
        SearchRequest(query="Find web crawler", mode="private")


def test_deterministic_requirement_parser():
    parsed = basic_requirement_parse("Find a Python scraping tool", ["Python"], ["MIT"])
    assert parsed.preferred_languages == ["Python"]
    assert parsed.license_allowlist == ["MIT"]