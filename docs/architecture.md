# Architecture

## Components

1. `safety.py` normalizes input URLs, restricts schemes and ports, rejects local hostnames, and checks that resolved destination addresses are globally routable.
2. `fetcher.py` retrieves one HTML page. It applies connect/read timeouts, a small redirect limit, a response-size cap, certificate verification, and HTML content-type checks.
3. `analyzer.py` extracts visible page text and calculates explainable indicators. It does not make an ownership determination.
4. `cli.py` exposes command-line arguments and optional JSON output.
5. `gui.py` provides a Tkinter form and displays the same JSON report.

## Data flow

```text
User input
   |
   v
URL validation and public-address check
   |
   v
Bounded HTTP(S) retrieval
   |
   v
HTML title and visible-text extraction
   |
   v
Domain / organization / identifier comparisons
   |
   v
Normalized evidence score + limitations
   |
   +--> Tkinter report
   +--> CLI JSON report
```

## Network behavior

The application performs a small number of ordinary HTTP GET requests to the user-provided public site and any validated redirect targets. It does not scan ports, brute-force paths, submit forms, authenticate, exploit vulnerabilities, or attempt to change remote data.
