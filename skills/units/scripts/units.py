#!/usr/bin/env python3
"""units: deterministic unit conversion with exact factors.

Within a dimension (length, mass, volume, speed, data) we convert via a factor to a
base unit. Temperature is AFFINE (0 C != 0 F), so it uses formulas, not factors —
the most common conversion mistake. Cross-dimension conversions (length -> mass)
error rather than producing nonsense.
"""
from __future__ import annotations

import argparse
import json
import sys

# Factor = how many base units one of this unit equals.
# Base units: meter, gram, liter, meter/second, byte.
FACTORS = {
    "length": {
        "base": "m",
        "units": {"mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
                  "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344,
                  "nmi": 1852.0},
    },
    "mass": {
        "base": "g",
        "units": {"mg": 0.001, "g": 1.0, "kg": 1000.0, "t": 1_000_000.0,
                  "oz": 28.349523125, "lb": 453.59237, "st": 6350.29318},
    },
    "volume": {
        "base": "l",
        "units": {"ml": 0.001, "l": 1.0, "m3": 1000.0,
                  "tsp": 0.00492892159375, "tbsp": 0.01478676478125,
                  "floz": 0.0295735295625, "cup": 0.2365882365,
                  "pt": 0.473176473, "qt": 0.946352946, "gal": 3.785411784},
    },
    "speed": {
        "base": "mps",
        "units": {"mps": 1.0, "kmh": 1000.0 / 3600.0, "mph": 1609.344 / 3600.0,
                  "fps": 0.3048, "knot": 1852.0 / 3600.0},
    },
    "data": {
        "base": "byte",
        "units": {"bit": 0.125, "byte": 1.0, "kb": 1000.0, "mb": 1e6, "gb": 1e9,
                  "tb": 1e12, "kib": 1024.0, "mib": 1024.0 ** 2,
                  "gib": 1024.0 ** 3, "tib": 1024.0 ** 4},
    },
}

TEMP_UNITS = {"c", "f", "k"}


def _find_dimension(unit: str) -> str | None:
    for dim, spec in FACTORS.items():
        if unit in spec["units"]:
            return dim
    if unit in TEMP_UNITS:
        return "temperature"
    return None


def convert_temperature(value: float, frm: str, to: str) -> float:
    # Normalize to Celsius, then to target. Affine, not multiplicative.
    if frm == "c":
        c = value
    elif frm == "f":
        c = (value - 32.0) * 5.0 / 9.0
    elif frm == "k":
        c = value - 273.15
    else:
        raise ValueError(f"Unknown temperature unit: {frm!r}")
    if to == "c":
        return c
    if to == "f":
        return c * 9.0 / 5.0 + 32.0
    if to == "k":
        return c + 273.15
    raise ValueError(f"Unknown temperature unit: {to!r}")


def convert(value: float, frm: str, to: str) -> dict:
    frm, to = frm.lower(), to.lower()
    dim_from, dim_to = _find_dimension(frm), _find_dimension(to)
    if dim_from is None:
        raise ValueError(f"Unknown unit: {frm!r}")
    if dim_to is None:
        raise ValueError(f"Unknown unit: {to!r}")
    if dim_from != dim_to:
        raise ValueError(
            f"Incompatible dimensions: {frm!r} is {dim_from}, {to!r} is {dim_to}")

    if dim_from == "temperature":
        result = convert_temperature(value, frm, to)
    else:
        spec = FACTORS[dim_from]["units"]
        result = value * spec[frm] / spec[to]

    return {"value": value, "from": frm, "to": to,
            "dimension": dim_from, "result": result}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Deterministic unit conversion.")
    p.add_argument("--value", required=True, type=float)
    p.add_argument("--from", dest="frm", required=True)
    p.add_argument("--to", dest="to", required=True)
    p.add_argument("--round", type=int, default=None, help="round result to N places")
    args = p.parse_args(argv)
    try:
        out = convert(args.value, args.frm, args.to)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    if args.round is not None:
        out["result"] = round(out["result"], args.round)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
