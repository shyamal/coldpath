#!/usr/bin/env python3
"""now-tz: timezone-aware current time. Deterministic — never guess the clock."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def now_in(tz_name: str, at: datetime | None = None) -> dict:
    """Return the current (or given) instant rendered in the IANA zone `tz_name`.

    `at` lets tests inject a fixed UTC instant; in normal use it is None and we
    read the real clock. Raises ValueError on an unknown zone — we never guess a
    "nearby" zone, because a silently wrong timezone is worse than an error.
    """
    try:
        zone = ZoneInfo(tz_name)
    except (ZoneInfoNotFoundError, ValueError, ModuleNotFoundError) as exc:
        raise ValueError(f"Unknown timezone: {tz_name!r}") from exc

    instant = at if at is not None else datetime.now(timezone.utc)
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=timezone.utc)

    local = instant.astimezone(zone)
    offset = local.utcoffset()
    offset_seconds = int(offset.total_seconds()) if offset is not None else 0
    sign = "+" if offset_seconds >= 0 else "-"
    off_abs = abs(offset_seconds)
    offset_str = f"{sign}{off_abs // 3600:02d}:{(off_abs % 3600) // 60:02d}"
    dst = local.dst()

    return {
        "timezone": tz_name,
        "local_time": local.isoformat(),
        "utc_time": instant.astimezone(timezone.utc).isoformat(),
        "utc_offset": offset_str,
        "utc_offset_seconds": offset_seconds,
        "is_dst": bool(dst) and dst.total_seconds() != 0,
        "abbreviation": local.tzname(),
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Current time in a specific IANA timezone.")
    p.add_argument("--tz", required=True, help="IANA zone name, e.g. Asia/Colombo")
    args = p.parse_args(argv)
    try:
        result = now_in(args.tz)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
