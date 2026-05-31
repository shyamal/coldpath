---
name: currency
description: >
  Convert an amount of money from one currency to another using a live exchange
  rate. Use this skill WHENEVER a task involves converting between currencies, "how
  much is X USD in EUR", prices in a foreign currency, or any money conversion — even
  in passing. Never state an exchange rate or a converted amount from memory: rates
  change constantly and your training data is stale. The rate must be fetched live.
---

# currency

Two failure modes here: (1) inventing or reusing an out-of-date exchange rate, and
(2) float rounding that quietly loses cents. This skill fetches the rate live and
does the money math in `Decimal`, returning the rate, its source, and its as-of
timestamp so the answer is auditable.

## How to use

Run the script — do NOT state a rate or compute the conversion yourself:

```bash
python scripts/convert.py --amount 100 --from USD --to LKR
```

Report the converted amount AND the rate with its `as_of` date, e.g.
"100 USD = 29,540.00 LKR at 295.40 (rate as of <date>)". The as-of date matters —
it tells the user how fresh the rate is.

## Output

JSON: `amount`, `from`, `to`, `rate`, `converted`, `as_of`, `source`.

## Rules

- Requires network access to fetch the rate. If the script errors (no network,
  bad currency code), say so plainly — never fall back to a remembered rate.
- Use standard 3-letter ISO codes (USD, EUR, JPY, LKR). Map currency names or
  symbols to codes before calling.
- Always surface the `as_of` date so the user knows the rate's freshness.
