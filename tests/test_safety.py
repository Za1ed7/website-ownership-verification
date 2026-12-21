import socket

import pytest

from website_ownership_verification.safety import (
    UnsafeTargetError,
    ensure_public_host,
    normalize_url,
)


def test_normalize_url_adds_https_and_removes_fragment():
    assert normalize_url("Example.com/path#section") == "https://example.com/path"


@pytest.mark.parametrize("url", [
    "file:///etc/passwd",
    "ftp://example.com",
    "http://localhost",
    "http://service.local",
    "http://user:pass@example.com",
    "http://example.com:8080",
])
def test_rejects_unsupported_or_local_urls(url):
    with pytest.raises(UnsafeTargetError):
        normalize_url(url)


def test_rejects_private_ip_address():
    with pytest.raises(UnsafeTargetError):
        ensure_public_host("127.0.0.1", 443)


def test_rejects_hostname_resolving_to_private_ip(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.5", 443))],
    )
    with pytest.raises(UnsafeTargetError):
        ensure_public_host("example.test", 443)
