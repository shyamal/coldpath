#!/usr/bin/env python3
"""currency: convert money using a LIVE rate fetched at call time.

Money math uses Decimal, never float, so cents don't drift. The rate, its source,
and its as-of date are always returned with the result. If the network fails we
error loudly — we never invent or reuse a stale rate.

Default rate source: open.er-api.com (free, no API key). The fetcher is injected
so tests run fully offline.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

API_URL = "https://open.er-api.com/v6/latest/{base}"

# Minor-unit (decimal places) for common currencies; default 2.
MINOR_UNITS = {"JPY": 0, "KRW": 0, "VND": 0, "ISK": 0, "CLP": 0, "BHD": 3,
               "KWD": 3, "OMR": 3, "TND": 3}


def _http_fetch(base: str) -> dict:
    url = API_URL.format(base=base)
    with urllib.request.urlopen(url, timeout=10) as resp:  # noqa: S310
        return json.loads(resp.read().decode("utf-8"))


def get_rate(base: str, quote: str, fetcher=_http_fetch) -> dict:
    """Return the conversion rate base->quote plus metadata. base==quote short-circuits."""
    base, quote = base.upper(), quote.upper()
    if base == quote:
        return {"rate": Decimal(1), "as_of": None, "source": "identity"}
    try:
        data = fetcher(base)
    except Exception as exc:  # network / parse failures
        raise RuntimeError(f"Could not fetch exchange rate for {base}: {exc}") from exc

    if data.get("result") == "error":
        raise ValueError(f"Rate provider error for base {base!r}: "
                         f"{data.get('error-type', 'unknown')}")
    rates = data.get("rates") or data.get("conversion_rates") or {}
    if quote not in rates:
        raise ValueError(f"Unknown or unsupported currency code: {quote!r}")
    return {
        "rate": Decimal(str(rates[quote])),
        "as_of": data.get("time_last_update_utc") or data.get("date"),
        "source": "open.er-api.com",
    }


def quantize_money(amount: Decimal, currency: str) -> Decimal:
    places = MINOR_UNITS.get(currency.upper(), 2)
    q = Decimal(1) if places == 0 else Decimal(10) ** -places
    return amount.quantize(q, rounding=ROUND_HALF_UP)


def convert(amount, base: str, quote: str, fetcher=_http_fetch) -> dict:
    try:
        amt = Decimal(str(amount))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Invalid amount: {amount!r}") from exc
    info = get_rate(base, quote, fetcher=fetcher)
    raw = amt * info["rate"]
    result = quantize_money(raw, quote)
    return {
        "amount": str(quantize_money(amt, base)),
        "from": base.upper(),
        "to": quote.upper(),
        "rate": str(info["rate"]),
        "converted": str(result),
        "as_of": info["as_of"],
        "source": info["source"],
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Convert money using a live FX rate.")
    p.add_argument("--amount", required=True)
    p.add_argument("--from", dest="base", required=True)
    p.add_argument("--to", dest="quote", required=True)
    args = p.parse_args(argv)
    try:
        out = convert(args.amount, args.base, args.quote)
    except (ValueError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
