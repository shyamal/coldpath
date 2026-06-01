#!/usr/bin/env python3
"""rank: deterministic sorting and ranking at scale.

LLMs miscount and reorder when asked to sort or rank long lists, and they handle
ties inconsistently. This does it in code with explicit, named tie methods and
stable ordering. Works on plain numbers or CSV rows.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys


def _maybe_number(s):
    """Parse numeric strings to float for correct ordering; leave others as-is."""
    try:
        return float(s)
    except (TypeError, ValueError):
        return s


def rank_values(values, *, descending=True, method="competition"):
    """Rank values. Methods (matching common conventions):

    - competition ("1224"): ties share the lowest rank, next rank skips.
    - dense ("1223"): ties share a rank, next rank does NOT skip.
    - ordinal ("1234"): every item gets a distinct rank; ties broken by input order.
    The return preserves INPUT order, each item annotated with its rank.
    """
    if method not in {"competition", "dense", "ordinal"}:
        raise ValueError(f"Unknown ranking method {method!r}")
    indexed = list(enumerate(values))
    # Stable sort by value; reverse for descending.
    ordered = sorted(indexed, key=lambda iv: iv[1], reverse=descending)

    ranks = {}  # input index -> rank
    last_value = object()
    dense_rank = 0
    for position, (idx, val) in enumerate(ordered):
        if method == "ordinal":
            ranks[idx] = position + 1
            continue
        if val != last_value:
            dense_rank += 1
            comp_rank = position + 1
            last_value = val
            cur_comp = comp_rank
        ranks[idx] = dense_rank if method == "dense" else cur_comp
    return [{"value": values[i], "rank": ranks[i]} for i in range(len(values))]


def top_n(values, n, *, descending=True):
    if n < 0:
        raise ValueError("n must be >= 0")
    return sorted(values, reverse=descending)[:n]


def percentile(values, p):
    """The p-th percentile (0-100) via linear interpolation on sorted data."""
    if not values:
        raise ValueError("no data")
    if not 0 <= p <= 100:
        raise ValueError("percentile must be between 0 and 100")
    s = sorted(values)
    if len(s) == 1:
        return float(s[0])
    rank = (p / 100) * (len(s) - 1)
    lo = int(rank)
    hi = min(lo + 1, len(s) - 1)
    frac = rank - lo
    return float(s[lo]) + (float(s[hi]) - float(s[lo])) * frac


def sort_rows(rows, keys, *, descending=False):
    """Stable multi-key sort of CSV rows (list of dicts). keys applied left-to-right.

    Achieved by sorting on successive keys from last to first (stable sort property).
    """
    out = list(rows)
    for key in reversed(keys):
        if out and key not in out[0]:
            raise ValueError(f"Unknown column {key!r}")
        out.sort(key=lambda r: _maybe_number(r[key]), reverse=descending)
    return out


def _read_lines(path):
    with open(path, "r", encoding="utf-8") as fh:
        return [_maybe_number(line.strip()) for line in fh if line.strip()]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Deterministic sorting and ranking.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("rank")
    r.add_argument("--file", required=True, help="one value per line")
    r.add_argument("--ascending", action="store_true")
    r.add_argument("--method", default="competition",
                   choices=["competition", "dense", "ordinal"])

    t = sub.add_parser("top")
    t.add_argument("--file", required=True)
    t.add_argument("--n", type=int, required=True)
    t.add_argument("--ascending", action="store_true")

    pc = sub.add_parser("percentile")
    pc.add_argument("--file", required=True)
    pc.add_argument("--p", type=float, required=True)

    s = sub.add_parser("sort")
    s.add_argument("--csv", required=True)
    s.add_argument("--keys", required=True, help="comma-separated column names")
    s.add_argument("--descending", action="store_true")

    args = p.parse_args(argv)
    try:
        if args.cmd == "rank":
            vals = _read_lines(args.file)
            out = {"ranked": rank_values(vals, descending=not args.ascending,
                                         method=args.method)}
        elif args.cmd == "top":
            vals = _read_lines(args.file)
            out = {"top": top_n(vals, args.n, descending=not args.ascending)}
        elif args.cmd == "percentile":
            vals = _read_lines(args.file)
            out = {"percentile": args.p, "value": percentile(vals, args.p)}
        elif args.cmd == "sort":
            with open(args.csv, "r", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            keys = [k.strip() for k in args.keys.split(",")]
            out = {"rows": sort_rows(rows, keys, descending=args.descending)}
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
