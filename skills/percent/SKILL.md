---
name: percent
description: >
  Do percentage and ratio math correctly: X% of Y, "X is what percent of Y",
  percentage change between two numbers, applying a markup or discount, the
  difference in percentage POINTS, and simplifying ratios. Use this skill WHENEVER a
  task involves a percentage or ratio — "what's 15% of 200", "percent increase from
  120 to 150", "apply a 20% discount", "that's how many percentage points" — even in
  passing. Percentage change, percentage points, and "percent of" are easy to mix up;
  do them in code.
---

# percent

Three classic mix-ups: confusing a percentage *change* with percentage *points*
(40% → 44% is +4 points but +10% relative), inverting "X% of Y" vs "X is what % of
Y", and applying discounts in the wrong direction. This skill separates them into
named operations and does the math in `Decimal`.

## How to use

Run the matching subcommand — do NOT compute the percentage yourself:

```bash
python scripts/percent.py of      --percent 15 --whole 200      # 15% of 200 = 30
python scripts/percent.py what     --part 30 --whole 200         # 30 is 15% of 200
python scripts/percent.py change   --old 120 --new 150           # +25%
python scripts/percent.py apply    --value 80 --percent 20       # +20% -> 96
python scripts/percent.py apply    --value 80 --percent 20 --decrease   # -20% -> 64
python scripts/percent.py points   --old 40 --new 44             # 4 percentage points
python scripts/percent.py ratio    --a 18 --b 24                 # 3:4
```

## Rules

- "Percentage points" and "percent change" are different — pick `points` when the two
  inputs are themselves percentages and the user wants their gap.
- A zero base for `what`/`change` raises an error (it's mathematically undefined);
  surface that rather than reporting 0 or infinity.
- Report the script's result and its `unit` field so "%" vs "percentage points" is
  never ambiguous.
