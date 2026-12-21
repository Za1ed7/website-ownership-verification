# Source Review and Project Scope

## Selected application

The supplied practice report describes two separate applications. This repository includes only the **Website Ownership Verification** application. The unrelated football-ticket sales website and its registration/purchase workflow are excluded from this project.

The selected application in the report accepts a website URL, organization name, registration number, phone number, and director name. It retrieves a page with `requests`, extracts text with BeautifulSoup, compares the domain label with the organization name, checks for generic company wording, and inspects public page text for optional organization details. It also checks the HTTPS certificate and produces a numeric score.

## Issues addressed in this implementation

- The original code used a `trust_score` name that could be interpreted as proof or probability of ownership. This project uses `evidence_score` and explains its limits.
- The original keyword count was multiplied directly by a weight. Since the count could exceed one, the resulting score was not consistently bounded. The revised score uses normalized components and an explicit available-weight denominator.
- The original implementation searched the raw HTML with regular expressions. The revised implementation compares normalized visible page text.
- The original request path did not specify network timeouts, response-size limits, or a redirect policy. The revised fetcher adds these controls and basic checks against non-public destinations.
- The original domain extraction used a simple split at the first period. The revised implementation handles `www` and documents that the remaining label heuristic is not a registrable-domain or ownership lookup.
- A successful TLS check is reported separately and is not treated as proof of organizational ownership.

## Claims not carried forward

The project does not claim that it can establish legal ownership, identify a registrant, perform a complete OSINT investigation, or provide a validated probability. The sample terminal output in the report is treated as an illustration of the original program, not as an independently reproduced result.
