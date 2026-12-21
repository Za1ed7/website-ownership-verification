"""Command-line interface for Website Ownership Verification."""

from __future__ import annotations

import argparse
import json
import sys

from .analyzer import analyze_site
from .fetcher import FetchError
from .safety import UnsafeTargetError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="website-ownership-check",
        description="Collect public indicators relating a website to an organization.",
    )
    parser.add_argument("url", help="Public website URL")
    parser.add_argument("organization", help="Organization name to compare")
    parser.add_argument("--registration-id", help="Optional public registration identifier")
    parser.add_argument("--phone", help="Optional public organization phone number")
    parser.add_argument("--director", help="Optional public director name")
    parser.add_argument("--output", help="Optional path for a JSON report")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = analyze_site(
            args.url,
            args.organization,
            registration_id=args.registration_id,
            phone=args.phone,
            director=args.director,
        )
    except (ValueError, FetchError, UnsafeTargetError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    print(rendered)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as file:
            file.write(rendered + "\n")
        print(f"\nReport saved to: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
