"""Tests for now-tz. We inject a fixed UTC instant so results are deterministic."""
import os
import sys
from datetime import datetime, timezone

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import now  # noqa: E402


# A fixed reference instant: 2026-01-15 12:00:00 UTC (winter — no northern DST).
WINTER = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)
# A summer instant: 2026-07-15 12:00:00 UTC (northern DST active).
SUMMER = datetime(2026, 7, 15, 12, 0, 0, tzinfo=timezone.utc)


def test_utc_itself():
    r = now.now_in("UTC", at=WINTER)
    assert r["utc_offset"] == "+00:00"
    assert r["utc_offset_seconds"] == 0
    assert r["is_dst"] is False


def test_half_hour_offset_colombo():
    # Sri Lanka is UTC+5:30 year-round, no DST.
    r = now.now_in("Asia/Colombo", at=WINTER)
    assert r["utc_offset"] == "+05:30"
    assert r["utc_offset_seconds"] == 5 * 3600 + 30 * 60
    assert r["is_dst"] is False
    assert r["local_time"].startswith("2026-01-15T17:30")


def test_negative_offset_new_york_winter():
    # New York winter is EST = UTC-5.
    r = now.now_in("America/New_York", at=WINTER)
    assert r["utc_offset"] == "-05:00"
    assert r["is_dst"] is False
    assert r["local_time"].startswith("2026-01-15T07:00")


def test_dst_active_in_summer_new_york():
    # New York summer is EDT = UTC-4, DST active.
    r = now.now_in("America/New_York", at=SUMMER)
    assert r["utc_offset"] == "-04:00"
    assert r["is_dst"] is True


def test_southern_hemisphere_dst_is_winter_in_north():
    # Sydney observes DST during the northern winter (Jan).
    r = now.now_in("Australia/Sydney", at=WINTER)
    assert r["is_dst"] is True
    assert r["utc_offset"] == "+11:00"


def test_quarter_hour_offset_kathmandu():
    # Nepal is UTC+5:45 — a 45-minute offset.
    r = now.now_in("Asia/Kathmandu", at=WINTER)
    assert r["utc_offset"] == "+05:45"


def test_unknown_zone_raises():
    with pytest.raises(ValueError):
        now.now_in("Mars/Olympus_Mons", at=WINTER)


def test_unknown_zone_does_not_guess():
    # A made-up descriptive name must error, not fall back to UTC/local.
    # (Note: "Greenwich" itself IS a real IANA alias, so we use a clearly fake one.)
    with pytest.raises(ValueError):
        now.now_in("Greenwich Mean Time", at=WINTER)


def test_utc_time_is_preserved():
    r = now.now_in("Asia/Colombo", at=WINTER)
    assert r["utc_time"].startswith("2026-01-15T12:00")


def test_cli_runs(capsys):
    rc = now.main(["--tz", "UTC"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "utc_offset" in out


def test_cli_bad_zone_returns_error_code():
    rc = now.main(["--tz", "Not/AZone"])
    assert rc == 2
