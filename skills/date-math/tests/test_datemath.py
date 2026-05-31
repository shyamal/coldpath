"""Tests for date-math — the edge cases LLMs blow: month-end, leap years, business days."""
import os
import sys
from datetime import date

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import datemath as dm  # noqa: E402


def test_month_end_rollover_jan31_plus_one_month():
    # Jan 31 + 1 month must clamp to Feb 28 (2026 is not a leap year).
    assert dm.add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)


def test_month_end_rollover_leap_year():
    # In 2028 (leap year), Jan 31 + 1 month = Feb 29.
    assert dm.add_months(date(2028, 1, 31), 1) == date(2028, 2, 29)


def test_add_months_crosses_year():
    assert dm.add_months(date(2026, 11, 15), 3) == date(2027, 2, 15)


def test_subtract_months():
    assert dm.add_months(date(2026, 3, 31), -1) == date(2026, 2, 28)


def test_add_calendar_days_across_leap_day():
    # 2028-02-28 + 1 day = 2028-02-29 (leap day exists).
    assert dm.add_calendar(date(2028, 2, 28), days=1) == date(2028, 2, 29)


def test_business_days_skip_weekend():
    # Friday 2026-03-06 + 1 business day = Monday 2026-03-09.
    assert dm.add_business_days(date(2026, 3, 6), 1) == date(2026, 3, 9)


def test_business_days_skip_holiday():
    # Thursday + 1 business day would be Friday, but Friday is a holiday -> Monday.
    fri = date(2026, 3, 6)
    res = dm.add_business_days(date(2026, 3, 5), 1, holidays=[fri])
    assert res == date(2026, 3, 9)


def test_business_days_90_from_march_3():
    # Deterministic reference value computed by the same logic; locks behavior.
    start = date(2026, 3, 3)  # a Tuesday
    res = dm.add_business_days(start, 90)
    # 90 business days = 18 weeks exactly -> 18*7 = 126 calendar days later, same weekday.
    assert res == date(2026, 7, 7)
    assert res.weekday() == start.weekday()


def test_negative_business_days():
    # Monday - 1 business day = previous Friday.
    assert dm.add_business_days(date(2026, 3, 9), -1) == date(2026, 3, 6)


def test_business_days_between_excludes_start_includes_end():
    # Mon -> Fri same week = 4 business days.
    assert dm.business_days_between(date(2026, 3, 2), date(2026, 3, 6)) == 4


def test_business_days_between_negative_when_reversed():
    assert dm.business_days_between(date(2026, 3, 6), date(2026, 3, 2)) == -4


def test_diff_calendar_days_full_year():
    out = dm.diff(date(2026, 1, 1), date(2026, 12, 31))
    assert out["calendar_days"] == 364


def test_next_weekday_excludes_today():
    # 2026-06-01 is a Monday; "next monday" should be 7 days later, not today.
    assert dm.next_weekday(date(2026, 6, 1), "monday") == date(2026, 6, 8)


def test_next_weekday_basic():
    # From Monday 2026-06-01, next Tuesday is 2026-06-02.
    assert dm.next_weekday(date(2026, 6, 1), "tuesday") == date(2026, 6, 2)


def test_invalid_date_raises():
    with pytest.raises(ValueError):
        dm.parse_date("2026-13-40")


def test_invalid_weekday_raises():
    with pytest.raises(ValueError):
        dm.next_weekday(date(2026, 6, 1), "funday")


def test_cli_add_business(capsys):
    rc = dm.main(["add", "--date", "2026-03-03", "--business-days", "90"])
    assert rc == 0
    assert "2026-07-07" in capsys.readouterr().out


def test_cli_bad_date_returns_error_code():
    rc = dm.main(["add", "--date", "not-a-date", "--days", "1"])
    assert rc == 2
