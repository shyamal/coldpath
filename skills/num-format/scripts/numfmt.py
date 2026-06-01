#!/usr/bin/env python3
"""num-format: deterministic number rounding and formatting.

Rounding is where "obvious" answers go wrong: 2.5 rounds to 2 under banker's
rounding (the IEEE/Python default) but to 3 under half-up (what most people mean).
The mode is therefore explicit. Significant figures, thousands grouping, and fixed
decimals all use Decimal so there's no binary-float drift (0.1 + 0.2 etc.).
"""
from __future__ import annotations

import argparse
import json
import sys
from decimal import (ROUND_CEILING, ROUND_DOWN, ROUND_FLOOR, ROUND_HALF_EVEN,
                     ROUND_HALF_UP, ROUND_UP, Decimal, InvalidOperation, localcontext)

MODES = {
    "half_up": ROUND_HALF_UP,        # 2.5 -> 3, -2.5 -> -3  (most people's default)
    "half_even": ROUND_HALF_EVEN,    # 2.5 -> 2, 3.5 -> 4    (banker's; Python default)
    "up": ROUND_UP,                  # away from zero
    "down": ROUND_DOWN,              # toward zero (truncate)
    "ceiling": ROUND_CEILING,        # toward +inf
    "floor": ROUND_FLOOR,            # toward -inf
}


def _dec(value) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Not a number: {value!r}") from exc


def round_value(value, places: int = 0, mode: str = "half_up") -> Decimal:
    """Round to `places` decimal places using the named mode (default half_up)."""
    if mode not in MODES:
        raise ValueError(f"Unknown rounding mode {mode!r}; choose from {sorted(MODES)}")
    d = _dec(value)
    quant = Decimal(1).scaleb(-places)  # 10**-places
    return d.quantize(quant, rounding=MODES[mode])


def significant_figures(value, sig: int, mode: str = "half_up") -> Decimal:
    """Round to `sig` significant figures. 0 stays 0; works for tiny/huge magnitudes."""
    if sig <= 0:
        raise ValueError("significant figures must be >= 1")
    d = _dec(value)
    if d == 0:
        return Decimal(0)
    with localcontext() as ctx:
        ctx.prec = max(sig + 5, 28)
        exponent = d.adjusted()  # power of ten of the most significant digit
        quant = Decimal(1).scaleb(exponent - sig + 1)
        return d.quantize(quant, rounding=MODES[mode])


def format_number(value, decimals: int | None = None, *, thousands: str = ",",
                  decimal_point: str = ".", mode: str = "half_up") -> str:
    """Format with grouping. If decimals is None, keep the value's own precision."""
    d = round_value(value, decimals, mode) if decimals is not None else _dec(value)
    neg = d < 0
    d = abs(d)
    sign = "-" if neg and d != 0 else ""
    if decimals is not None:
        text = f"{d:.{decimals}f}"
    else:
        text = format(d, "f")
    int_part, _, frac_part = text.partition(".")
    # group integer part in threes
    grouped = ""
    while len(int_part) > 3:
        grouped = thousands + int_part[-3:] + grouped
        int_part = int_part[:-3]
    grouped = int_part + grouped
    return sign + grouped + (decimal_point + frac_part if frac_part else "")


def format_percent(value, decimals: int = 1, mode: str = "half_up") -> str:
    """value is a fraction: 0.1234 -> '12.3%'."""
    pct = round_value(_dec(value) * 100, decimals, mode)
    return f"{pct:.{decimals}f}%"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Deterministic number rounding/formatting.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("round")
    r.add_argument("--value", required=True)
    r.add_argument("--places", type=int, default=0)
    r.add_argument("--mode", default="half_up", choices=sorted(MODES))

    s = sub.add_parser("sigfig")
    s.add_argument("--value", required=True)
    s.add_argument("--figures", type=int, required=True)
    s.add_argument("--mode", default="half_up", choices=sorted(MODES))

    f = sub.add_parser("format")
    f.add_argument("--value", required=True)
    f.add_argument("--decimals", type=int, default=None)
    f.add_argument("--mode", default="half_up", choices=sorted(MODES))

    pc = sub.add_parser("percent")
    pc.add_argument("--value", required=True, help="a fraction, e.g. 0.125")
    pc.add_argument("--decimals", type=int, default=1)

    args = p.parse_args(argv)
    try:
        if args.cmd == "round":
            out = {"result": str(round_value(args.value, args.places, args.mode))}
        elif args.cmd == "sigfig":
            out = {"result": str(significant_figures(args.value, args.figures, args.mode))}
        elif args.cmd == "format":
            out = {"result": format_number(args.value, args.decimals, mode=args.mode)}
        elif args.cmd == "percent":
            out = {"result": format_percent(args.value, args.decimals)}
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
