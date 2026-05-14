#!/usr/bin/env python3
"""CLI entry point for jsfetch."""

from __future__ import annotations

import argparse
import json
import sys

from .render import render_page


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="jsfetch",
        description="Fetch a URL with a headless browser and print rendered content.",
    )
    p.add_argument("url", help="URL to fetch and render")
    p.add_argument(
        "-f", "--format",
        choices=["text", "html", "json"],
        default="text",
        help="Output format (default: text)",
    )
    p.add_argument(
        "-s", "--selector",
        default=None,
        help="CSS selector — extract only matching element",
    )
    p.add_argument(
        "--wait-until",
        choices=["networkidle", "load", "domcontentloaded"],
        default="networkidle",
        help="Page load state to wait for (default: networkidle)",
    )
    p.add_argument(
        "--timeout",
        type=int,
        default=30000,
        help="Timeout in ms (default: 30000)",
    )
    p.add_argument(
        "--wait-after",
        type=int,
        default=0,
        help="Extra ms to wait after load state is reached",
    )
    return p


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    result = render_page(
        args.url,
        wait_until=args.wait_until,
        timeout_ms=args.timeout,
        wait_after_ms=args.wait_after,
        selector=args.selector,
    )

    if args.format == "json":
        out = {
            "url": result.url,
            "final_url": result.final_url,
            "title": result.title,
            "status": result.status,
            "text": result.text,
            "html": result.html,
        }
        json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
    elif args.format == "html":
        sys.stdout.write(result.html)
        sys.stdout.write("\n")
    else:
        if result.title:
            print(f"# {result.title}\n")
        print(result.text)


if __name__ == "__main__":
    main()
