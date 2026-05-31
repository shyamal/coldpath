---
name: date-math
description: >
  Do date and duration arithmetic correctly: add or subtract days, business days,
  weeks, months, or years; find the difference between two dates; find "next Tuesday";
  count business days. Use this skill WHENEVER a task involves computing a date, a
  deadline, an age, a duration, "X days/weeks/months from <date>", "how many days
  until", business-day or working-day counts, or month-end rollovers. Do NOT do this
  arithmetic in your head — calendar math (leap years, month lengths, weekends,
  holidays) is exactly what LLMs get subtly wrong.
---

# date-math

"90 business days from March 3?" and "Jan 31 plus one month?" are the kind of
questions where a confident wrong answer is easy and a correct one requires real
calendar logic. This is deterministic, so route it to the script.

Two modes are deliberately separate so they're never confused:
- **calendar** days/weeks/months/years (month math clamps to the last valid day)
- **business** days (Mon-Fri, skipping any holidays you supply)

## How to use

Run the relevant subcommand — do NOT compute the result yourself.

Add calendar time:
```bash
python scripts/datemath.py add --date 2026-01-31 --months 1
```

Add business days (with optional holidays):
```bash
python scripts/datemath.py add --date 2026-03-03 --business-days 90 \
  --holiday 2026-05-25 --holiday 2026-07-03
```

Difference between two dates (add `--business` for working-day count):
```bash
python scripts/datemath.py diff --start 2026-01-01 --end 2026-12-31 --business
```

Next occurrence of a weekday:
```bash
python scripts/datemath.py next --date 2026-06-01 --weekday tuesday
```

## Rules

- Pick calendar vs business mode based on the user's wording ("business/working
  days" → business mode). If unclear, state which you used.
- Dates are ISO `YYYY-MM-DD`. If the user gives another format, convert to ISO
  first, then pass it in.
- Report the result date AND its weekday from the script output. Don't restate or
  recompute it.
