---
name: num-format
description: >
  Round and format numbers correctly: round to N decimal places with a chosen
  rounding mode, round to significant figures, add thousands separators, fix decimal
  places, or format a fraction as a percentage. Use this skill WHENEVER a task needs
  a number rounded or formatted for display — "round to 2 decimals", "to 3 sig figs",
  "format with commas", "as a percentage" — especially when the rounding mode matters
  (money, invoices, scientific values). Don't round in your head: half-up vs banker's
  rounding and significant figures are easy to get subtly wrong.
---

# num-format

Rounding looks trivial and isn't. 2.5 rounds to **2** under banker's rounding (what
Python and IEEE 754 do by default) but to **3** under half-up (what most people
expect). Significant figures and float drift (`0.1 + 0.2`) add more traps. This
skill makes the rounding mode explicit and does everything in `Decimal`.

## How to use

Run the relevant subcommand — do NOT round or format the number yourself:

```bash
python scripts/numfmt.py round   --value 2.5 --places 0 --mode half_up
python scripts/numfmt.py sigfig  --value 0.00012345 --figures 3
python scripts/numfmt.py format  --value 1234567.891 --decimals 2
python scripts/numfmt.py percent --value 0.1234 --decimals 1
```

## Rounding modes

- `half_up` — 2.5 → 3 (default; the everyday meaning of "round")
- `half_even` — 2.5 → 2, 3.5 → 4 (banker's rounding; use for stats/accounting standards)
- `up` / `down` — away from / toward zero
- `ceiling` / `floor` — toward +∞ / −∞

## Rules

- Default mode is `half_up` because that's what people usually mean. If the user's
  context implies banker's rounding (financial reporting, scientific convention),
  use `half_even` and say so.
- For money, decide places from the currency (2 for USD/EUR, 0 for JPY) and prefer
  `half_up`.
- Report the exact string the script returns — don't reformat it.
