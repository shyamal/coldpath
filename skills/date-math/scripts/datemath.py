#!/usr/bin/env python3
"""date-math: deterministic date & duration arithmetic.

Zero dependencies. Calendar-day math and business-day math are SEPARATE, explicit
modes so the agent can never silently confuse them. Month arithmetic clamps to the
last valid day (Jan 31 + 1 month = Feb 28/29), which is the convention people expect.
"""
from __future__ import annotations

import argparse
import calendar
import json
import sys
from datetime import date, timedelta

WEEKDAY_NAMES = ["monday", "tuesday", "wednesday", "thursday",
                 "friday", "saturday", "sunday"]


def parse_date(s: str) -> date:
    try:
        return date.fromisoformat(s)
    except ValueError as exc:
        raise ValueError(f"Invalid date {s!r}; expected ISO format YYYY-MM-DD") from exc


def add_months(d: date, months: int) -> date:
    """Add (or subtract) months, clamping the day to the target month's length."""
    total = d.month - 1 + months
    year = d.year + total // 12
    month = total % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, last_day))


def add_calendar(d: date, *, days=0, weeks=0, months=0, years=0) -> date:
    d = add_months(d, months + years * 12)
    return d + timedelta(days=days + weeks * 7)


def _holidays(holidays) -> set:
    return {h if isinstance(h, date) else parse_date(h) for h in (holidays or [])}


def add_business_days(d: date, n: int, holidays=None) -> date:
    """Move n business days from d (Mon-Fri, skipping any supplied holidays).

    n may be negative. The start date itself is not counted; we step until n
    business days have been traversed.
    """
    hol = _holidays(holidays)
    step = 1 if n >= 0 else -1
    remaining = abs(n)
    cur = d
    while remaining > 0:
        cur = cur + timedelta(days=step)
        if cur.weekday() < 5 and cur not in hol:
            remaining -= 1
    return cur


def business_days_between(start: date, end: date, holidays=None) -> int:
    """Count business days in (start, end] — i.e. excluding start, including end.

    Returns negative if end precedes start.
    """
    hol = _holidays(holidays)
    if start == end:
        return 0
    step = 1 if end > start else -1
    count = 0
    cur = start
    while cur != end:
        cur = cur + timedelta(days=step)
        if cur.weekday() < 5 and cur not in hol:
            count += step
    return count


def diff(start: date, end: date) -> dict:
    delta = end - start
    return {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "calendar_days": delta.days,
        "weeks": delta.days // 7,
        "weekday_of_end": WEEKDAY_NAMES[end.weekday()],
    }


def next_weekday(d: date, weekday_name: str) -> date:
    name = weekday_name.strip().lower()
    if name not in WEEKDAY_NAMES:
        raise ValueError(f"Unknown weekday {weekday_name!r}")
    target = WEEKDAY_NAMES.index(name)
    ahead = (target - d.weekday()) % 7
    ahead = ahead or 7  # "next" excludes today
    return d + timedelta(days=ahead)


def _build_add(args) -> dict:
    d = parse_date(args.date)
    if args.business_days is not None:
        result = add_business_days(d, args.business_days, args.holiday)
        kind = "business_days"
        amount = args.business_days
    else:
        result = add_calendar(d, days=args.days, weeks=args.weeks,
                              months=args.months, years=args.years)
        kind = "calendar"
        amount = {"days": args.days, "weeks": args.weeks,
                  "months": args.months, "years": args.years}
    return {
        "operation": "add",
        "mode": kind,
        "input_date": d.isoformat(),
        "amount": amount,
        "result_date": result.isoformat(),
        "result_weekday": WEEKDAY_NAMES[result.weekday()],
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Deterministic date arithmetic.")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add", help="add/subtract from a date")
    a.add_argument("--date", required=True)
    a.add_argument("--days", type=int, default=0)
    a.add_argument("--weeks", type=int, default=0)
    a.add_argument("--months", type=int, default=0)
    a.add_argument("--years", type=int, default=0)
    a.add_argument("--business-days", type=int, default=None,
                   help="if set, use business-day math (ignores other units)")
    a.add_argument("--holiday", action="append",
                   help="holiday date YYYY-MM-DD to skip (repeatable)")

    df = sub.add_parser("diff", help="difference between two dates")
    df.add_argument("--start", required=True)
    df.add_argument("--end", required=True)
    df.add_argument("--business", action="store_true",
                    help="also report business days between")
    df.add_argument("--holiday", action="append")

    nx = sub.add_parser("next", help="next occurrence of a weekday")
    nx.add_argument("--date", required=True)
    nx.add_argument("--weekday", required=True)

    args = p.parse_args(argv)
    try:
        if args.cmd == "add":
            out = _build_add(args)
        elif args.cmd == "diff":
            out = diff(parse_date(args.start), parse_date(args.end))
            if args.business:
                out["business_days"] = business_days_between(
                    parse_date(args.start), parse_date(args.end), args.holiday)
        elif args.cmd == "next":
            r = next_weekday(parse_date(args.date), args.weekday)
            out = {"operation": "next", "from": args.date,
                   "weekday": args.weekday.lower(), "result_date": r.isoformat()}
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
