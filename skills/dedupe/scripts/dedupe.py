#!/usr/bin/env python3
"""dedupe: deterministic dedupe and set operations over lists, at any scale.

LLMs silently drop or mangle items when asked to dedupe long lists. This does it in
code: order-stable, with an exact mode (normalized keys) and an optional fuzzy mode
(pure-Python similarity ratio, no dependencies). Every run reports counts in and out
so nothing disappears unaccounted for.
"""
from __future__ import annotations

import argparse
import json
import sys


def normalize(s: str, *, casefold=True, strip=True, collapse_ws=True) -> str:
    if strip:
        s = s.strip()
    if collapse_ws:
        s = " ".join(s.split())
    if casefold:
        s = s.casefold()
    return s


def dedupe_exact(items, *, casefold=True, strip=True, collapse_ws=True) -> dict:
    """First occurrence wins; order preserved. Returns kept list + removed items."""
    seen = set()
    kept, removed = [], []
    for item in items:
        key = normalize(item, casefold=casefold, strip=strip, collapse_ws=collapse_ws)
        if key in seen:
            removed.append(item)
        else:
            seen.add(key)
            kept.append(item)
    return {"mode": "exact", "input_count": len(items),
            "kept_count": len(kept), "removed_count": len(removed),
            "kept": kept, "removed": removed}


def _ratio(a: str, b: str) -> float:
    """Similarity in [0,1] via normalized Levenshtein distance. Pure Python."""
    if a == b:
        return 1.0
    if not a or not b:
        return 0.0
    la, lb = len(a), len(b)
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
        prev = cur
    dist = prev[lb]
    return 1.0 - dist / max(la, lb)


def dedupe_fuzzy(items, threshold=0.9, *, casefold=True, strip=True,
                 collapse_ws=True) -> dict:
    """Keep the first of each near-duplicate cluster. O(n*k) over kept representatives.

    threshold is the minimum similarity (0-1) to treat two strings as duplicates.
    """
    kept, removed = [], []
    norms = []  # normalized form of each kept representative
    for item in items:
        key = normalize(item, casefold=casefold, strip=strip, collapse_ws=collapse_ws)
        if any(_ratio(key, n) >= threshold for n in norms):
            removed.append(item)
        else:
            norms.append(key)
            kept.append(item)
    return {"mode": "fuzzy", "threshold": threshold, "input_count": len(items),
            "kept_count": len(kept), "removed_count": len(removed),
            "kept": kept, "removed": removed}


def set_op(a, b, op, *, casefold=True, strip=True, collapse_ws=True) -> dict:
    def keymap(items):
        out = {}
        for it in items:
            out.setdefault(normalize(it, casefold=casefold, strip=strip,
                                     collapse_ws=collapse_ws), it)
        return out
    ka, kb = keymap(a), keymap(b)
    sa, sb = set(ka), set(kb)
    if op == "union":
        keys = list(dict.fromkeys(list(ka) + list(kb)))
        result = [ka.get(k, kb.get(k)) for k in keys]
    elif op == "intersection":
        result = [ka[k] for k in ka if k in sb]
    elif op == "difference":
        result = [ka[k] for k in ka if k not in sb]
    else:
        raise ValueError(f"Unknown set op: {op!r}")
    return {"operation": op, "a_count": len(a), "b_count": len(b),
            "result_count": len(result), "result": result}


def _read_items(path):
    with open(path, "r", encoding="utf-8") as fh:
        return [line.rstrip("\n") for line in fh if line.strip() != ""]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Deterministic dedupe and set ops.")
    p.add_argument("--file", help="text file, one item per line")
    p.add_argument("--fuzzy", action="store_true", help="near-duplicate mode")
    p.add_argument("--threshold", type=float, default=0.9)
    p.add_argument("--case-sensitive", action="store_true")
    p.add_argument("--op", choices=["union", "intersection", "difference"],
                   help="set operation against --file-b")
    p.add_argument("--file-b", help="second file for set operations")
    args = p.parse_args(argv)

    if not args.file:
        print(json.dumps({"error": "provide --file"}), file=sys.stderr)
        return 2
    cf = not args.case_sensitive
    try:
        items = _read_items(args.file)
        if args.op:
            if not args.file_b:
                raise ValueError("--op requires --file-b")
            out = set_op(items, _read_items(args.file_b), args.op, casefold=cf)
        elif args.fuzzy:
            out = dedupe_fuzzy(items, args.threshold, casefold=cf)
        else:
            out = dedupe_exact(items, casefold=cf)
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
