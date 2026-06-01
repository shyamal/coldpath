---
name: rank
description: >
  Sort and rank data correctly and at scale: rank a list with proper tie handling
  (competition/dense/ordinal), take the top-N, compute a percentile, or do a stable
  multi-column sort of CSV rows. Use this skill WHENEVER a task involves ordering or
  ranking — "rank these scores", "top 10 by revenue", "sort the CSV by date then
  name", "what's the 90th percentile" — especially with more than a handful of items.
  LLMs silently reorder, drop, or mis-tie items when sorting by hand; do it in code.
---

# rank

Ask a model to rank 500 rows and it will quietly transpose or drop some, and tie
handling (do two equal scores both get rank 1? does the next get 2 or 3?) is
inconsistent. This skill sorts deterministically and stably, with explicit tie
methods.

## How to use

Put values one per line (or use a CSV for multi-key sort). Run — do NOT order the
list yourself:

```bash
python scripts/rank.py rank --file scores.txt --method competition
python scripts/rank.py top  --file scores.txt --n 10
python scripts/rank.py percentile --file scores.txt --p 90
python scripts/rank.py sort --csv people.csv --keys "dept,salary" --descending
```

## Tie methods (for `rank`)

- `competition` — equal values share the lowest rank; the next rank skips (1, 2, 2, 4).
- `dense` — equal values share a rank; the next rank does not skip (1, 2, 2, 3).
- `ordinal` — every item gets a unique rank; ties broken by input order (1, 2, 3, 4).

Default is descending (rank 1 = largest). Add `--ascending` to flip.

## Rules

- Pick the tie method the user means: sports/leaderboards usually want `competition`.
  State which you used.
- Multi-key `sort` is stable and applies keys left-to-right (first key is primary).
- For large inputs, trust the script's counts and ordering — don't re-sort by eye.
