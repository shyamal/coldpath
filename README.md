# ColdPath

**Send the boring stuff to code.**

> Deterministic, tested skills for the things LLMs always get wrong — time, timezones, dates, money, units, and large-N dedupe.

Your agent has two paths. The **hot path** is the fast, creative LLM. The **cold path** is the deterministic, always-correct route for work a language model should never *guess* at. ColdPath is a drop-in library of skills that route those tasks to real code — so your agent stops telling you "it's 3 a.m. in Greenwich."

Every skill is a folder with a `SKILL.md` (tells the agent when and how to use it) and a small, fully tested script (does the actual work). The recurring rule across all of them: **run the script, trust its output — never compute the answer yourself.**

## Why

Most agent bugs in this category aren't reasoning failures — they're a language model doing arithmetic it was never going to get right. As one practitioner put it, "most tokens were being spent on deterministic work that never needed a language model in the first place." ColdPath is that work, written once, tested hard, and packaged to drop in.

## The skills

| Skill | Fixes | Engine |
|---|---|---|
| `now-tz` | "What time is it?" → wrong/UTC guess | stdlib `zoneinfo` |
| `date-math` | "90 business days from March 3?" | stdlib date logic + holidays |
| `currency` | Stale/invented FX rates, float money errors | live API + `Decimal` |
| `units` | km↔mi, °C↔°F that are "close-ish" | exact factors + affine temp |
| `dedupe` | "Remove dupes from 4,000 rows" at scale | normalized keys + fuzzy mode |
| `num-format` | half-up vs banker's rounding, sig figs, grouping | `Decimal` + explicit modes |
| `percent` | percent change vs points, "% of" mix-ups | `Decimal` percentage ops |
| `rank` | sorting/ranking at scale, tie handling | stable sort + tie methods |
| `extract` | emails/URLs/IPs/dates from text, validated | regex + validation |
| `hashid` | hashes & UUIDs an LLM can't compute by hand | `hashlib` / `uuid` / Luhn |

All skills are **zero-dependency** (Python 3.9+ standard library only). No install headaches.

## Install

Each skill is a standard Agent Skill folder. Drop the ones you want into your agent's skills directory:

```bash
git clone https://github.com/YOUR_ORG/coldpath.git
./coldpath/install.sh ~/.claude/skills      # or your agent's skills path
```

Or install a single skill:

```bash
cp -r coldpath/skills/now-tz ~/.claude/skills/
```

## Use directly (CLI)

Every script runs standalone, no agent required:

```bash
python skills/now-tz/scripts/now.py --tz "Asia/Colombo"
python skills/date-math/scripts/datemath.py add --date 2026-03-03 --business-days 90
python skills/currency/scripts/convert.py --amount 100 --from USD --to LKR
python skills/units/scripts/units.py --value 100 --from km --to mi
python skills/dedupe/scripts/dedupe.py --file rows.csv --fuzzy --threshold 0.9
```

## Tests

The test suite *is* the product. Run it all:

```bash
pip install pytest
pytest skills/ -v
```

CI runs every test on every push (see `.github/workflows/ci.yml`).

## Add a skill (#6 and beyond)

1. Copy any existing skill folder as a template.
2. Write the engine in `scripts/` — pure function + an `argparse` CLI. No guessing, errors loudly on bad input.
3. Write `SKILL.md`: a one-paragraph *why*, a numbered *how* that calls the script, and a *rules* block that forbids the agent from computing the answer itself.
4. Add `tests/` covering correctness, edge cases, and error behavior. Green CI is the bar for merge.

Good candidates next: roman-numeral / base conversion, interval & overlap math, IBAN/ISBN/EAN checksums, JSON/CSV schema validation, and statistical summaries (mean/median/stddev) over large inputs.

## License

MIT — see [LICENSE](LICENSE).
