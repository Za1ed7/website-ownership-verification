# Website Ownership Verification

[![Tests](https://github.com/Za1ed7/website-ownership-verification/actions/workflows/tests.yml/badge.svg)](https://github.com/Za1ed7/website-ownership-verification/actions/workflows/tests.yml)
![CI Python](https://img.shields.io/badge/CI%20Python-3.12-blue?logo=python&logoColor=white)
[![License](https://img.shields.io/github/license/Za1ed7/website-ownership-verification?label=license)](https://github.com/Za1ed7/website-ownership-verification/blob/main/LICENSE)

**Author:** `Za1ed7`
**Project type:** Educational OSINT prototype
**Language:** Python
**Interface:** Tkinter desktop GUI and command-line interface

## Overview

Website Ownership Verification collects and compares public, page-level indicators that may connect a website with a named organization. It checks the website's domain label, visible page text, optional public identifiers, generic organizational wording, HTTP response status, and whether an HTTPS connection completed with certificate verification enabled.

The project is an educational OSINT aid. It does **not** prove legal ownership, identify the domain registrant, or produce a probability that an organization owns a website. Its `evidence_score` is a transparent summary of the selected page-level indicators only.

## Features

- Accepts a public website URL and organization name.
- Optionally checks a public registration identifier, phone number, and director name against visible page text.
- Compares the first domain label with the supplied organization name.
- Extracts the HTML page title and visible text with BeautifulSoup.
- Reports whether an HTTPS page was retrieved with Requests certificate verification enabled.
- Produces an explainable 0–100 evidence score with indicator details and limitations.
- Provides a Tkinter GUI, a CLI, and JSON report output.
- Uses bounded requests, redirect limits, response-size limits, timeouts, and basic checks against non-public IP destinations.

## What the score means

The score is calculated from available indicators:

| Indicator | Weight |
|---|---:|
| Domain-label similarity | 40% |
| Organization name appears in visible page text | 25% |
| Supplied identifiers found in visible page text | 30% |
| Generic organizational wording | 5% |

When optional identifiers are not supplied, their weight is removed from the denominator. The displayed score is therefore normalized over the indicators available for that run.

A high score means that several selected indicators were present on the inspected page. It does not mean that ownership has been verified. Generic wording and copied text are weak signals. HTTPS certificate verification protects the connection but does not establish a relationship between a domain and a company.

## Requirements

- Python 3.10 or later
- `requests`
- `beautifulsoup4`
- Tkinter (usually included with standard desktop Python installations)

## Installation

```bash
python -m venv .venv
```

Activate the environment:

```powershell
.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Install dependencies and the project:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

To install test dependencies too:

```bash
pip install -e ".[test]"
```

## Run the desktop application

```bash
python scripts/run_gui.py
```

Or:

```bash
python -m website_ownership_verification.gui
```

## Run from the command line

```bash
website-ownership-check https://example.com "Example Corporation"
```

Optional public details can be supplied:

```bash
website-ownership-check https://example.com "Example Corporation" \
  --registration-id 1234567890 \
  --phone "+1 555 010 1234" \
  --director "Alex Example" \
  --output report.json
```

The CLI prints a JSON report. Use only information that is lawfully available for the intended OSINT purpose.

## Tests

```bash
python -m pytest
```

The tests use mocked responses and do not contact real websites.

## Responsible use

Use this tool only for lawful research of publicly accessible websites and information. Do not use the output as the sole basis for accusations, employment decisions, financial decisions, or other consequential actions. Review original sources manually and record the date and context of any findings. See [`docs/responsible-use.md`](docs/responsible-use.md).

## Project structure

```text
src/website_ownership_verification/  Application package
  analyzer.py                        Evidence extraction and scoring
  fetcher.py                         Bounded public-page retrieval
  safety.py                          URL validation and destination checks
  gui.py                             Tkinter interface
  cli.py                             Command-line interface
tests/                               Automated unit tests
docs/                                Architecture, methodology, and review notes
scripts/                             GUI and CLI launchers
data/                                Dataset guidance (no dataset included)
artifacts/                           Reserved for user-generated reports
```

## Limitations

- The tool inspects one HTML page and does not crawl a whole site.
- It does not query authoritative domain registrar, RDAP, corporate registry, or DNS history records.
- Organization-name similarity is language-dependent and may miss transliterations, abbreviations, and subsidiaries.
- Some sites render their content with JavaScript; this tool does not run a browser engine.
- Basic DNS destination checks reduce risk but cannot eliminate every network race or DNS-rebinding scenario.
- A website can display copied or false company details.

## License

MIT. See [`LICENSE`](LICENSE).
