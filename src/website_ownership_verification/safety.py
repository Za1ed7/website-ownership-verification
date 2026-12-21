"""Input validation and basic protections for outbound website requests."""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlsplit, urlunsplit


class UnsafeTargetError(ValueError):
    """Raised when a URL does not identify a permitted public web target."""


def normalize_url(value: str) -> str:
    """Normalize a user-supplied URL and allow only ordinary HTTP(S) URLs."""
    raw = (value or "").strip()
    if not raw:
        raise UnsafeTargetError("Enter a website URL.")
    if "://" not in raw:
        raw = f"https://{raw}"

    try:
        parsed = urlsplit(raw)
        port = parsed.port
    except ValueError as exc:
        raise UnsafeTargetError("The URL or port is invalid.") from exc

    scheme = parsed.scheme.lower()
    if scheme not in {"http", "https"}:
        raise UnsafeTargetError("Only HTTP and HTTPS URLs are supported.")
    if not parsed.hostname:
        raise UnsafeTargetError("The URL must contain a hostname.")
    if parsed.username is not None or parsed.password is not None:
        raise UnsafeTargetError("URLs containing usernames or passwords are not allowed.")
    if port not in {None, 80, 443}:
        raise UnsafeTargetError("Only standard web ports (80 and 443) are allowed.")

    hostname = parsed.hostname.rstrip(".").lower()
    if hostname == "localhost" or hostname.endswith(".localhost") or hostname.endswith(".local"):
        raise UnsafeTargetError("Local network hostnames are not allowed.")

    try:
        hostname = hostname.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise UnsafeTargetError("The hostname is invalid.") from exc

    netloc = hostname
    if port is not None:
        netloc = f"{hostname}:{port}"
    path = parsed.path or "/"
    return urlunsplit((scheme, netloc, path, parsed.query, ""))


def ensure_public_host(hostname: str, port: int) -> None:
    """Reject non-public IP destinations before making an outbound request.

    Every resolved address must be globally routable. This is a conservative
    check intended to reduce accidental access to localhost, private networks,
    link-local services, and other non-public destinations.
    """
    try:
        literal = ipaddress.ip_address(hostname)
    except ValueError:
        literal = None

    if literal is not None:
        if not literal.is_global:
            raise UnsafeTargetError("The target IP address is not publicly routable.")
        return

    try:
        records = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise UnsafeTargetError(f"Could not resolve the public hostname: {exc}") from exc

    addresses = {record[4][0] for record in records}
    if not addresses:
        raise UnsafeTargetError("The hostname did not resolve to an IP address.")

    for address in addresses:
        try:
            ip = ipaddress.ip_address(address)
        except ValueError as exc:
            raise UnsafeTargetError("The hostname resolved to an invalid IP address.") from exc
        if not ip.is_global:
            raise UnsafeTargetError(
                "The hostname resolves to a non-public IP address; the request was blocked."
            )
