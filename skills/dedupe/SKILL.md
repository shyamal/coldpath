---
name: dedupe
description: >
  Remove duplicates and run set operations (union, intersection, difference) over
  lists of any size — including large ones. Use this skill WHENEVER a task involves
  deduplicating rows/emails/names, "remove duplicates", "find unique values", "what's
  in list A but not B", or comparing two lists — especially when the list is long
  enough that doing it by hand would be error-prone. LLMs silently drop or miscount
  items at scale; this does it deterministically with exact in/out counts.
---

# dedupe

Ask a model to dedupe 4,000 rows and it will quietly lose some. Dedup and set math
are deterministic and must run in code. This skill is order-stable (first occurrence
wins), normalizes by default (case-folding, collapsed whitespace), and always
reports input/kept/removed counts so nothing vanishes silently.

## How to use

Put the items in a text file, one per line, then run — do NOT dedupe by reading the
list yourself:

Exact dedupe:
```bash
python scripts/dedupe.py --file items.txt
```

Fuzzy (near-duplicate) dedupe — catches typos and spacing variants:
```bash
python scripts/dedupe.py --file items.txt --fuzzy --threshold 0.9
```

Set operations between two files:
```bash
python scripts/dedupe.py --file a.txt --file-b b.txt --op difference
```

Add `--case-sensitive` to disable case-folding.

## Output

JSON with `input_count`, `kept_count`, `removed_count`, the `kept` list, and the
`removed` list. Always report the counts — they're the proof nothing was lost.

## Rules

- Default normalization folds case and collapses whitespace. If exact byte-identity
  matters, pass `--case-sensitive` and mention it.
- For fuzzy mode, higher `threshold` (→1.0) means stricter (only very close matches
  merge). State the threshold you used.
- Report counts, not just the deduped list — the in/out math is the guarantee.
