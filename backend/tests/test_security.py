from app.core.security import safe_public_github_url


def test_accepts_public_github_repo():
    assert safe_public_github_url("https://github.com/owner/repo")


def test_rejects_non_github_host():
    assert not safe_public_github_url("https://evil.example/owner/repo")


def test_rejects_http_and_embedded_credentials():
    assert not safe_public_github_url("http://github.com/owner/repo")
    assert not safe_public_github_url("https://user:pass@github.com/owner/repo")