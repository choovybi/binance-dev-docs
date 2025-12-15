#!/usr/bin/env python3
"""
Fetch a docs URL and print a best-effort plain-text extraction.

Use this when you need to bring a specific Binance Developers doc section into
local context (for example, to avoid guessing parameter lists) and you don't
have a richer browser/search tool available.

Notes:
- This is intentionally dependency-free (stdlib only).
- Some doc pages may require JavaScript to render. If the extracted text looks
  incomplete, fall back to asking the user for the relevant doc excerpt.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import textwrap
import urllib.request
from pathlib import Path


_RE_SCRIPT_STYLE = re.compile(r"(?is)<(script|style|noscript)\b.*?>.*?</\1>")
_RE_TAGS = re.compile(r"(?s)<[^>]+>")
_RE_WS = re.compile(r"[ \t]+\n")


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch a URL and extract best-effort visible text.")
    parser.add_argument("--url", required=True, help="The URL to fetch.")
    parser.add_argument(
        "--out",
        help="Optional output file path. If omitted, prints to stdout.",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Write raw response body instead of extracted text.",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=float,
        default=30.0,
        help="HTTP timeout in seconds. Default: 30.",
    )
    return parser.parse_args(argv)


def _fetch(url: str, timeout_seconds: float) -> tuple[bytes, str]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; binance-dev-docs-skill/1.0; +https://developers.binance.com/)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
        content_type = resp.headers.get("Content-Type", "")
        body = resp.read()
        return body, content_type


def _extract_text(body: bytes, content_type: str) -> str:
    charset = "utf-8"
    match = re.search(r"(?i)charset=([^\s;]+)", content_type)
    if match:
        charset = match.group(1).strip("\"'")

    text = body.decode(charset, errors="replace")
    text = _RE_SCRIPT_STYLE.sub("", text)
    text = _RE_TAGS.sub("\n", text)
    text = html.unescape(text)
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    compact = "\n".join(lines)
    compact = _RE_WS.sub("\n", compact)
    return compact.strip()


def main(argv: list[str]) -> int:
    args = _parse_args(argv)
    try:
        body, content_type = _fetch(args.url, args.timeout_seconds)
    except Exception as exc:  # noqa: BLE001 - CLI tool
        msg = f"Fetch failed for {args.url}: {exc}"
        print(msg, file=sys.stderr)
        return 2

    output: str | bytes
    if args.raw:
        output = body
    else:
        output = _extract_text(body, content_type)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(output, bytes):
            out_path.write_bytes(output)
        else:
            out_path.write_text(output, encoding="utf-8")
        return 0

    if isinstance(output, bytes):
        sys.stdout.buffer.write(output)
        return 0

    sys.stdout.write(output)
    if not output.endswith("\n"):
        sys.stdout.write("\n")

    if not output:
        print(
            textwrap.dedent(
                """
                Note: extracted text is empty. The page may be JS-rendered or blocked.
                Provide the doc excerpt manually to avoid guessing.
                """
            ).strip(),
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
