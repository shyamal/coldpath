#!/usr/bin/env python3
"""extract: deterministic structured extraction from text, with validation.

LLMs hallucinate or drop matches when pulling emails/URLs/IPs/numbers out of text,
and "looks like an IP" (999.999.999.999) slips through. This extracts with real
regexes AND validates each hit, so output is grounded in the input and well-formed.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import re
import sys

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
URL_RE = re.compile(r"https?://[^\s<>\"')]+", re.IGNORECASE)
IPV4_RE = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
# numbers: optional sign, digits with optional thousands commas, optional decimals
NUMBER_RE = re.compile(r"[-+]?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[-+]?\d+(?:\.\d+)?")


def _dedupe(seq):
    return list(dict.fromkeys(seq))


def _trim_url(u: str) -> str:
    """Drop trailing sentence punctuation a greedy match grabs (e.g. 'a.org.')."""
    return u.rstrip(".,;:!?'\")]}>")


def _valid_date(s: str) -> bool:
    from datetime import date
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def extract(kind: str, text: str, *, dedupe=True, validate=True) -> dict:
    if kind == "emails":
        hits = EMAIL_RE.findall(text)
    elif kind == "urls":
        hits = [_trim_url(h) for h in URL_RE.findall(text)]
    elif kind == "ipv4":
        hits = IPV4_RE.findall(text)
        if validate:
            hits = [h for h in hits if _valid_ipv4(h)]
    elif kind == "dates":
        hits = DATE_RE.findall(text)
        if validate:
            hits = [h for h in hits if _valid_date(h)]
    elif kind == "numbers":
        hits = NUMBER_RE.findall(text)
    else:
        raise ValueError(f"Unknown kind {kind!r}; "
                         "choose emails, urls, ipv4, dates, numbers")
    if dedupe:
        hits = _dedupe(hits)
    return {"kind": kind, "count": len(hits), "matches": hits}


def _valid_ipv4(s: str) -> bool:
    try:
        ipaddress.IPv4Address(s)
        return True
    except ipaddress.AddressValueError:
        return False


def extract_pattern(pattern: str, text: str, *, dedupe=True) -> dict:
    """Generic regex with optional named groups; returns groupdicts when present."""
    try:
        rx = re.compile(pattern)
    except re.error as exc:
        raise ValueError(f"Invalid regex: {exc}") from exc
    if rx.groupindex:
        results = [m.groupdict() for m in rx.finditer(text)]
        return {"kind": "pattern", "count": len(results), "matches": results}
    hits = rx.findall(text)
    if dedupe:
        hits = _dedupe(hits)
    return {"kind": "pattern", "count": len(hits), "matches": hits}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Extract structured data from text.")
    p.add_argument("--kind", choices=["emails", "urls", "ipv4", "dates", "numbers"])
    p.add_argument("--pattern", help="custom regex (overrides --kind)")
    p.add_argument("--file", help="read text from file (else use --text)")
    p.add_argument("--text", help="text to scan")
    p.add_argument("--no-dedupe", action="store_true")
    p.add_argument("--no-validate", action="store_true")
    args = p.parse_args(argv)

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            print(json.dumps({"error": str(exc)}), file=sys.stderr)
            return 2
    elif args.text is not None:
        text = args.text
    else:
        text = sys.stdin.read()

    try:
        if args.pattern:
            out = extract_pattern(args.pattern, text, dedupe=not args.no_dedupe)
        elif args.kind:
            out = extract(args.kind, text, dedupe=not args.no_dedupe,
                          validate=not args.no_validate)
        else:
            raise ValueError("provide --kind or --pattern")
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
