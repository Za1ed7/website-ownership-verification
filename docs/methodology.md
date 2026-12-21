# Methodology

## Inputs

- Required: website URL and organization name.
- Optional: public registration identifier (for example, an organization registration number), public phone number, and director name.

## Evidence indicators

### Domain-label similarity (40%)

The first label of the final URL hostname is compared with a compact form of the supplied organization name using `difflib.SequenceMatcher`. This is a string-similarity heuristic, not a domain-registration lookup.

### Organization name on page (25%)

The supplied organization name is normalized and searched in the visible text extracted from the HTML page.

### Optional identifiers (30%)

When the user supplies one or more identifiers, each is compared with visible page text. Numeric identifiers and phone numbers are compared by their digits; a director name is compared as normalized text. The component score is the fraction of supplied identifiers found.

### Generic organizational wording (5%)

The program checks a small list of generic phrases, including “official website”, “официальный сайт”, “компания”, and “организация”. These phrases are weak context indicators and do not prove affiliation.

## Score normalization

The points from the available components are divided by the total weight of the components that were applicable for that run. Optional identifier weight is excluded when no optional identifier was provided. The resulting evidence score is bounded from 0 to 100.

## TLS interpretation

For HTTPS requests, Requests performs certificate verification by default. A successful HTTPS retrieval is reported as `tls_certificate_verified: true`. This confirms that the client completed a TLS connection under the configured certificate-validation behavior. It does not prove that the organization owns or controls the domain.

## Output

The report contains the requested and final URLs, HTTP status, page title, domain, individual indicators, identifier matches, the normalized evidence score, a qualitative label, and explicit limitations.
