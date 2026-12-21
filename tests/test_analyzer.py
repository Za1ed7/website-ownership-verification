from website_ownership_verification.analyzer import WebsiteOwnershipAnalyzer
from website_ownership_verification.fetcher import PageFetch


class FakeFetcher:
    def __call__(self, url):
        return PageFetch(
            requested_url="https://example.com",
            final_url="https://example.com/",
            status_code=200,
            html="<html><title>Example</title></html>",
            title="Example",
            text="Example Corporation — official website. Registration 1234567890. Phone 79001234567. Example Director.",
            tls_verified=True,
        )


def test_analyzer_reports_indicators_and_limits_score_to_100():
    analyzer = WebsiteOwnershipAnalyzer(fetcher=FakeFetcher())
    result = analyzer.analyze(
        "https://example.com",
        "Example Corporation",
        registration_id="1234567890",
        phone="+7 (900) 123-45-67",
        director="Example Director",
    )

    assert result["domain"] == "example.com"
    assert result["organization_name_found"] is True
    assert all(item["found_on_page"] for item in result["identifiers"])
    assert result["tls_certificate_verified"] is True
    assert 0 <= result["evidence_score"] <= 100
    assert "not a probability of ownership" in result["limitations"][0]


def test_optional_identifiers_are_not_required():
    analyzer = WebsiteOwnershipAnalyzer(fetcher=FakeFetcher())
    result = analyzer.analyze("https://example.com", "Example Corporation")
    assert result["identifiers"] == []
    assert result["evidence_score"] <= 100


def test_organization_name_is_required():
    analyzer = WebsiteOwnershipAnalyzer(fetcher=FakeFetcher())
    try:
        analyzer.analyze("https://example.com", " ")
    except ValueError as exc:
        assert "organization name" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
