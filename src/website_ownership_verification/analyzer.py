"""Transparent evidence scoring for a public website and an organization."""

from __future__ import annotations

import re
from difflib import SequenceMatcher
from urllib.parse import urlsplit

from .fetcher import FetchError, PageFetch, fetch_public_page
from .safety import UnsafeTargetError

KEYWORDS = (
    "official website",
    "официальный сайт",
    "компания",
    "организация",
)


def _compact(value: str) -> str:
    return re.sub(r"[^a-zа-яё0-9]+", "", (value or "").casefold())


def _digits(value: str) -> str:
    return re.sub(r"\D+", "", value or "")


def _domain_label(hostname: str) -> str:
    labels = hostname.lower().rstrip(".").split(".")
    if labels and labels[0] == "www":
        labels = labels[1:]
    return labels[0] if labels else ""


def _identifier_match(page_text: str, label: str, value: str, digits_only: bool = False) -> dict:
    if digits_only:
        needle = _digits(value)
        haystack = _digits(page_text)
    else:
        needle = _compact(value)
        haystack = _compact(page_text)
    found = bool(needle) and needle in haystack
    return {"label": label, "provided": value, "found_on_page": found}


def _support_label(score: float) -> str:
    if score < 35:
        return "limited public evidence"
    if score < 70:
        return "some public evidence"
    return "multiple supporting indicators"


class WebsiteOwnershipAnalyzer:
    """Analyze public indicators; this tool does not verify legal ownership."""

    def __init__(self, fetcher=fetch_public_page):
        self._fetcher = fetcher

    def analyze(
        self,
        site_url: str,
        organization_name: str,
        registration_id: str | None = None,
        phone: str | None = None,
        director: str | None = None,
    ) -> dict:
        organization_name = (organization_name or "").strip()
        if len(organization_name) < 2:
            raise ValueError("Enter an organization name containing at least two characters.")

        page: PageFetch = self._fetcher(site_url)
        hostname = urlsplit(page.final_url).hostname or ""
        domain_token = _compact(_domain_label(hostname))
        organization_token = _compact(organization_name)
        domain_similarity = SequenceMatcher(None, domain_token, organization_token).ratio()

        page_text = page.text or ""
        compact_text = _compact(page_text)
        organization_found = bool(organization_token) and organization_token in compact_text

        identifiers = []
        optional_values = (
            ("Registration ID", registration_id, True),
            ("Phone", phone, True),
            ("Director name", director, False),
        )
        for label, value, digits_only in optional_values:
            if value and value.strip():
                identifiers.append(_identifier_match(page_text, label, value.strip(), digits_only))

        keyword_matches = [keyword for keyword in KEYWORDS if keyword.casefold() in page_text.casefold()]

        # Weighted, explainable indicators. Optional identifiers are excluded
        # from the denominator when the user has not supplied them.
        points = domain_similarity * 40.0
        available_weight = 40.0
        indicators = [{
            "name": "domain_name_similarity",
            "weight": 40,
            "value": round(domain_similarity, 3),
            "points": round(domain_similarity * 40.0, 2),
            "description": "Similarity between the first domain label and the organization name.",
        }]

        points += 25.0 if organization_found else 0.0
        available_weight += 25.0
        indicators.append({
            "name": "organization_name_on_page",
            "weight": 25,
            "value": organization_found,
            "points": 25.0 if organization_found else 0.0,
            "description": "Whether the supplied organization name appears in visible page text.",
        })

        if identifiers:
            identifier_ratio = sum(item["found_on_page"] for item in identifiers) / len(identifiers)
            identifier_points = identifier_ratio * 30.0
            points += identifier_points
            available_weight += 30.0
            indicators.append({
                "name": "provided_identifiers_on_page",
                "weight": 30,
                "value": round(identifier_ratio, 3),
                "points": round(identifier_points, 2),
                "description": "Share of supplied identifiers found in visible page text.",
            })

        keyword_points = 5.0 if keyword_matches else 0.0
        points += keyword_points
        available_weight += 5.0
        indicators.append({
            "name": "organizational_language",
            "weight": 5,
            "value": keyword_matches,
            "points": keyword_points,
            "description": "Presence of generic company or official-website wording; weak evidence only.",
        })

        evidence_score = round((points / available_weight) * 100.0, 1)
        return {
            "requested_url": page.requested_url,
            "final_url": page.final_url,
            "http_status": page.status_code,
            "page_title": page.title,
            "organization_name": organization_name,
            "domain": hostname,
            "domain_similarity": round(domain_similarity, 3),
            "organization_name_found": organization_found,
            "identifiers": identifiers,
            "keyword_matches": keyword_matches,
            "tls_certificate_verified": page.tls_verified,
            "evidence_score": evidence_score,
            "evidence_label": _support_label(evidence_score),
            "indicators": indicators,
            "limitations": [
                "This score summarizes page-level indicators; it is not a probability of ownership.",
                "A valid HTTPS certificate protects a connection but does not prove that the organization owns the domain.",
                "Public page text can be copied, outdated, incomplete, or deliberately misleading.",
                "This tool does not consult authoritative company registries, domain registrars, or legal ownership records.",
                "The result must be reviewed manually and should not be used as the sole basis for a consequential decision.",
            ],
        }


def analyze_site(site_url: str, organization_name: str, registration_id: str | None = None,
                 phone: str | None = None, director: str | None = None) -> dict:
    """Convenience wrapper used by the command-line and desktop interfaces."""
    return WebsiteOwnershipAnalyzer().analyze(
        site_url, organization_name, registration_id, phone, director
    )
