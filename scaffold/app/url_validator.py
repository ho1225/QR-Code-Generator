from urllib.parse import urlparse

MAX_URL_LENGTH = 2048

BLOCKED_DOMAINS = {
    "evil.com",
    "malware.example.com",
    "phishing.example.com",
}


def is_blocked_domain(hostname: str | None) -> bool:
    if hostname is None:
        return True
    return hostname.lower() in BLOCKED_DOMAINS


def validate_url(url: str) -> str:
    """Format check, normalization, and blocklist validation."""
    # TODO: Implement this function
    #
    # Design decision: normalization keeps the same destination URL mapping to
    # the same token (no duplicates); blocklist validation prevents short links
    # from becoming phishing vectors.
    #
    # Hints:
    # 1. Validate: length within MAX_URL_LENGTH, scheme is http/https via
    #    urlparse(), hostname is not in is_blocked_domain(). Raise ValueError otherwise.
    # 2. Normalize and return: lowercase, strip trailing slash, upgrade http→https.
    if len(url) > MAX_URL_LENGTH:
        raise ValueError("URL exceeds maximum length")

    parsed = urlparse(url)
    scheme = (parsed.scheme or "").lower()
    if scheme not in {"http", "https"}:
        raise ValueError("URL scheme must be http or https")

    hostname = parsed.hostname
    if hostname is None:
        raise ValueError("URL must include a valid hostname")

    if is_blocked_domain(hostname):
        raise ValueError("URL hostname is blocked")

    normalized_scheme = "https"
    normalized_host = hostname.lower()
    netloc = normalized_host
    if parsed.port:
        netloc = f"{normalized_host}:{parsed.port}"

    normalized_path = parsed.path or ""
    if normalized_path.endswith("/"):
        normalized_path = normalized_path.rstrip("/")

    normalized = parsed._replace(
        scheme=normalized_scheme,
        netloc=netloc,
        path=normalized_path,
    )
    return normalized.geturl()
