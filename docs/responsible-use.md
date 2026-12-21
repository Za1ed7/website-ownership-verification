# Responsible Use and Safety

This application is intended for educational OSINT work using publicly accessible information.

## Permitted scope

- Inspect a public website that you are authorized to research.
- Compare content that the website makes publicly visible.
- Use public organization details only when their use is lawful and appropriate.

## Network safeguards

- Only HTTP and HTTPS URLs are accepted.
- Only standard web ports 80 and 443 are accepted.
- Localhost and `.local` hostnames are rejected.
- DNS results are checked and non-global IP destinations are blocked before each request.
- Redirects are followed manually and revalidated.
- Requests use timeouts and a maximum HTML response size of 1.5 MB.
- TLS certificate verification remains enabled.

These safeguards reduce risk but are not a complete security boundary. DNS can change between validation and connection, and the HTTP client may resolve a hostname again. Use the tool in a trusted environment and do not treat it as a substitute for network isolation.

## Interpretation safeguards

- An evidence score is not a probability and is not a legal ownership finding.
- A valid TLS certificate does not establish company ownership.
- Page text and contact details may be copied, outdated, misleading, or planted.
- A low score does not prove that a company is unrelated to a website.
- Verify important findings through independent, authoritative sources.

Do not use this prototype as the sole basis for accusations, financial decisions, employment decisions, or other consequential actions. Do not use it to harass, dox, or target private individuals.
