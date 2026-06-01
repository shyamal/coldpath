#!/usr/bin/env python3
"""percent: deterministic percentage and ratio math.

The recurring confusions this fixes: percentage *change* vs percentage *points*,
"X% of Y" vs "X is what % of Y", and markup/discount direction. All math is in
Decimal. Division by a zero base raises rather than returning a nonsense number.
"""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation
from math import gcd


def _dec(value) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Not a number: {value!r}") from exc


def percent_of(percent, whole) -> Decimal:
    """X% of Y. e.g. percent_of(15, 200) -> 30."""
    return _dec(percent) / Decimal(100) * _dec(whole)


def what_percent(part, whole) -> Decimal:
    """What percent is `part` of `whole`. e.g. what_percent(30, 200) -> 15."""
    w = _dec(whole)
    if w == 0:
        raise ValueError("whole is zero; 'what percent of zero' is undefined")
    return _dec(part) / w * Decimal(100)


def percent_change(old, new) -> Decimal:
    """Signed percentage change from old to new. +25 means a 25% increase."""
    o = _dec(old)
    if o == 0:
        raise ValueError("base value is zero; percentage change from zero is undefined")
    return (_dec(new) - o) / o * Decimal(100)


def apply_percent(value, percent, *, decrease=False) -> Decimal:
    """Increase (or decrease) `value` by `percent`. Markup / discount."""
    factor = Decimal(1) + (_dec(percent) / Decimal(100)) * (Decimal(-1) if decrease else Decimal(1))
    return _dec(value) * factor


def percentage_points(old_pct, new_pct) -> Decimal:
    """Difference in percentage POINTS (not relative change). 40% -> 44% = 4 points."""
    return _dec(new_pct) - _dec(old_pct)


def simplify_ratio(a, b) -> dict:
    """Simplify an integer ratio a:b to lowest terms. Non-integers are scaled first."""
    da, db = _dec(a), _dec(b)
    if db == 0:
        raise ValueError("ratio denominator is zero")
    # Scale both to integers by their max decimal exponent.
    scale = max(-da.as_tuple().exponent, -db.as_tuple().exponent, 0)
    ia = int(da * (10 ** scale))
    ib = int(db * (10 ** scale))
    g = gcd(ia, ib) or 1
    return {"a": ia // g, "b": ib // g, "ratio": f"{ia // g}:{ib // g}"}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Deterministic percentage & ratio math.")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("of", help="X% of Y")
    a.add_argument("--percent", required=True)
    a.add_argument("--whole", required=True)

    b = sub.add_parser("what", help="what percent part is of whole")
    b.add_argument("--part", required=True)
    b.add_argument("--whole", required=True)

    c = sub.add_parser("change", help="percent change old -> new")
    c.add_argument("--old", required=True)
    c.add_argument("--new", required=True)

    d = sub.add_parser("apply", help="increase/decrease value by percent")
    d.add_argument("--value", required=True)
    d.add_argument("--percent", required=True)
    d.add_argument("--decrease", action="store_true")

    e = sub.add_parser("points", help="difference in percentage points")
    e.add_argument("--old", required=True)
    e.add_argument("--new", required=True)

    r = sub.add_parser("ratio", help="simplify a:b")
    r.add_argument("--a", required=True)
    r.add_argument("--b", required=True)

    args = p.parse_args(argv)
    try:
        if args.cmd == "of":
            out = {"result": str(percent_of(args.percent, args.whole))}
        elif args.cmd == "what":
            out = {"result": str(what_percent(args.part, args.whole)), "unit": "%"}
        elif args.cmd == "change":
            out = {"result": str(percent_change(args.old, args.new)), "unit": "%"}
        elif args.cmd == "apply":
            out = {"result": str(apply_percent(args.value, args.percent,
                                               decrease=args.decrease))}
        elif args.cmd == "points":
            out = {"result": str(percentage_points(args.old, args.new)),
                   "unit": "percentage points"}
        elif args.cmd == "ratio":
            out = simplify_ratio(args.a, args.b)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
