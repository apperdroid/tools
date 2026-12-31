import re
from urllib.parse import urlparse


def safe_public_github_url(url: str) -> bool:
    """Accept only canonical public github.com repository URLs."""
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "github.com":
        return False
    if parsed.username or parsed.password or parsed.port:
        return False
    parts = [p for p in parsed.path.split("/") if p]
    return len(parts) >= 2 and all(re.fullmatch(r"[A-Za-z0-9_.-]+", p) for p in parts[:2])


def redact_secret(value: str) -> str:
    return re.sub(r"(?i)(api[_-]?key|token|password)=([^&\s]+)", r"\1=[REDACTED]", value)