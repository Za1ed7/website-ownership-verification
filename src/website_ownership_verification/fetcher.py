"""Bounded HTTP retrieval for passive analysis of a public website."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup

from .safety import UnsafeTargetError, ensure_public_host, normalize_url

MAX_RESPONSE_BYTES = 1_500_000
MAX_REDIRECTS = 5
USER_AGENT = "WebsiteOwnershipVerification/1.0 (educational OSINT; contact: local-user)"


class FetchError(RuntimeError):
    """Raised when the target page cannot be retrieved safely."""


@dataclass(frozen=True)
class PageFetch:
    requested_url: str
    final_url: str
    status_code: int
    html: str
    title: str
    text: str
    tls_verified: bool


def fetch_public_page(url: str, timeout: tuple[float, float] = (5.0, 10.0)) -> PageFetch:
    """Fetch one HTML page, following a small number of validated redirects."""
    requested_url = normalize_url(url)
    current_url = requested_url

    with requests.Session() as session:
        session.headers.update({
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5",
        })
        for redirect_count in range(MAX_REDIRECTS + 1):
            parsed = urlsplit(current_url)
            port = parsed.port or (443 if parsed.scheme == "https" else 80)
            ensure_public_host(parsed.hostname or "", port)

            try:
                response = session.get(
                    current_url,
                    timeout=timeout,
                    allow_redirects=False,
                    stream=True,
                    verify=True,
                )
            except (requests.RequestException, UnsafeTargetError) as exc:
                raise FetchError(f"Website request failed: {exc}") from exc

            try:
                if response.status_code in {301, 302, 303, 307, 308}:
                    location = response.headers.get("Location")
                    if not location:
                        raise FetchError("The website returned a redirect without a Location header.")
                    if redirect_count >= MAX_REDIRECTS:
                        raise FetchError("The website exceeded the redirect limit.")
                    current_url = normalize_url(urljoin(current_url, location))
                    continue

                if response.status_code < 200 or response.status_code >= 400:
                    raise FetchError(f"The website returned HTTP status {response.status_code}.")

                content_type = response.headers.get("Content-Type", "").lower()
                if content_type and not any(kind in content_type for kind in ("text/html", "application/xhtml+xml")):
                    raise FetchError("The target did not return an HTML page.")

                chunks: list[bytes] = []
                total = 0
                for chunk in response.iter_content(chunk_size=16_384):
                    if not chunk:
                        continue
                    total += len(chunk)
                    if total > MAX_RESPONSE_BYTES:
                        raise FetchError("The HTML response is larger than the allowed 1.5 MB limit.")
                    chunks.append(chunk)
                raw = b"".join(chunks)
                encoding = response.encoding or "utf-8"
                html = raw.decode(encoding, errors="replace")
                soup = BeautifulSoup(html, "html.parser")
                title = soup.title.get_text(" ", strip=True) if soup.title else ""
                text = soup.get_text(" ", strip=True)
                return PageFetch(
                    requested_url=requested_url,
                    final_url=current_url,
                    status_code=response.status_code,
                    html=html,
                    title=title,
                    text=text,
                    tls_verified=(urlsplit(current_url).scheme == "https"),
                )
            finally:
                response.close()

    raise FetchError("The website could not be retrieved.")
