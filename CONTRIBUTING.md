# Contributing to ColdPath

ColdPath is a catalog of small, deterministic skills for work an LLM should never
guess at. The bar for a skill is simple: **it runs in code, it's fully tested, and
it errors loudly instead of guessing.** New packs are very welcome.

## The shape of a skill

Every skill is a self-contained folder under `skills/`:

```
skills/<name>/
├── SKILL.md            # when + how the agent uses it
├── scripts/<name>.py   # the deterministic engine (pure functions + argparse CLI)
└── tests/test_<name>.py
```

Keep skills **zero-dependency** (Python 3.9+ standard library) wherever possible —
it's what makes the pack drop-in. If a skill genuinely needs a third-party library,
say so in its `SKILL.md` and keep it isolated to that skill.

## Adding a skill

1. **Copy an existing skill** as a template (`now-tz` is the simplest).
2. **Write the engine** in `scripts/`: pure functions that do the work, plus an
   `argparse` CLI in `main()`. Return structured JSON. On bad input, raise
   `ValueError` (or print an error and exit non-zero from the CLI) — never produce a
   plausible-but-wrong answer.
3. **Write `SKILL.md`** with three parts:
   - a one-paragraph *why* (the failure mode it fixes),
   - a numbered *how* that calls the script and says "do NOT compute this yourself",
   - a *rules* block for edge cases and what to surface to the user.
   Make the `description` specific and a little pushy so the skill triggers reliably.
4. **Write tests** covering three tiers:
   - **correctness** — known input → known output,
   - **edge cases** — the failure modes the skill exists to fix,
   - **error behavior** — bad input raises / exits non-zero, never guesses.

## Running tests

```bash
pip install pytest
pytest skills/ -v
```

All tests must pass. CI runs the suite on Python 3.9, 3.11, and 3.12 for every push
and pull request (`.github/workflows/ci.yml`).

## Pull requests

- One skill (or one focused fix) per PR.
- Green CI is required to merge — the test suite *is* the product, so treat a missing
  edge-case test as a missing feature.
- Keep `SKILL.md` under ~500 lines and explain *why*, not just *what*.

## Good first packs

Number formatting & rounding · percentage/ratio math · sorting & ranking at scale ·
regex extraction with validation · hashing & ID generation.

Thanks for helping make agents boringly correct.
