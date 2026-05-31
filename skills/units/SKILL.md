---
name: units
description: >
  Convert between units of measurement exactly: length (km, mi, ft, m...), mass
  (kg, lb, oz...), temperature (C, F, K), volume (l, gal, cup...), speed (kmh, mph,
  knot...), and data sizes (MB, MiB, GB...). Use this skill WHENEVER a task involves
  a unit conversion — "how many miles is 100 km", "convert 350°F to Celsius", "what's
  5 lb in kg" — even casually. Don't do these in your head: factors and especially
  temperature formulas are easy to get "close but wrong".
---

# units

km↔mi, °C↔°F, lb↔kg conversions are deterministic but error-prone when estimated.
Temperature is the classic trap: it's affine (0°C ≠ 0°F), so it needs a formula, not
a multiply. This skill uses exact factors and proper temperature formulas, and
refuses cross-dimension nonsense (length → mass).

## How to use

Run the script — do NOT estimate the conversion:

```bash
python scripts/units.py --value 100 --from km --to mi
python scripts/units.py --value 350 --from f --to c --round 1
python scripts/units.py --value 5 --from lb --to kg --round 3
```

Use `--round N` for a clean display value, but report the unit and dimension from
the output too.

## Supported units

- length: mm cm m km in ft yd mi nmi
- mass: mg g kg t oz lb st
- temperature: c f k
- volume: ml l m3 tsp tbsp floz cup pt qt gal
- speed: mps kmh mph fps knot
- data: bit byte kb mb gb tb kib mib gib tib

## Rules

- Temperature uses `c`, `f`, `k` (not degrees symbols). Map "Fahrenheit"/"°F" → `f`.
- If the script reports incompatible dimensions, tell the user the conversion
  doesn't make sense — don't force a number.
- US volume units are assumed (US gallon, US cup). Note that if it matters.
