#!/usr/bin/env python3
"""
Compute an HMAC-SHA256 signature for a pre-built query string.

This is primarily for debugging and for "known-answer" tests when implementing
Binance signed REST requests. Verify the required signing algorithm and the
canonical string rules in the product-specific Binance docs you are using.
"""

from __future__ import annotations

import argparse
import hmac
import hashlib
import os
import sys


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compute HMAC-SHA256 signature for a query string (Binance-style signing).",
    )
    parser.add_argument(
        "--query",
        required=True,
        help="Query string exactly as signed, e.g. 'symbol=BTCUSDT&timestamp=...&recvWindow=...'.",
    )
    parser.add_argument(
        "--secret",
        default=os.environ.get("BINANCE_API_SECRET", ""),
        help="API secret. Defaults to env BINANCE_API_SECRET.",
    )
    parser.add_argument(
        "--encoding",
        default="utf-8",
        help="Text encoding used before signing. Default: utf-8.",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = _parse_args(argv)

    if not args.secret:
        print("Error: missing secret (pass --secret or set BINANCE_API_SECRET).", file=sys.stderr)
        return 2

    secret_bytes = args.secret.encode(args.encoding)
    query_bytes = args.query.encode(args.encoding)

    signature = hmac.new(secret_bytes, query_bytes, hashlib.sha256).hexdigest()
    print(signature)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
