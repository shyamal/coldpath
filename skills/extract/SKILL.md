---
name: extract
description: >
  Pull structured items out of free text and validate them: email addresses, URLs,
  IPv4 addresses, ISO dates, numbers, or a custom regex (with named groups). Use this
  skill WHENEVER a task involves finding or extracting things from a blob of text —
  "get all the emails from this", "pull the URLs out", "find the IP addresses",
  "extract every number" — especially from long or messy text. Doing it by reading
  risks missing matches or inventing ones; extract in code and validate each hit.
---

# extract

When a model reads text and lists "all the emails", it tends to miss some, duplicate
others, or invent a plausible-looking one — and "looks valid" strings like
`999.999.999.999` slip through. This skill uses real regexes and then *validates*
each match (IPv4 octets ≤ 255, dates are real calendar dates), so the output is
grounded in the actual input.

## How to use

Pass text via `--text`, `--file`, or stdin. Run — do NOT read off the matches yourself:

```bash
python scripts/extract.py --kind emails --file message.txt
python scripts/extract.py --kind ipv4  --text "ok 10.0.0.1 bad 999.1.1.1"
python scripts/extract.py --kind dates --file log.txt
python scripts/extract.py --pattern 'ORD-(?P<id>\d+)' --text "ORD-12 ORD-34"
```

## Kinds

`emails` · `urls` · `ipv4` (validated ≤255 per octet) · `dates` (validated ISO
`YYYY-MM-DD`) · `numbers` (signed, comma-grouped, decimals).

For anything else, pass `--pattern` with a regex. If it has named groups
`(?P<name>...)`, each match is returned as a structured object.

## Rules

- Results are de-duplicated by default and validated where it applies; pass
  `--no-dedupe` or `--no-validate` to turn that off.
- Report the `count` alongside the matches — it's the check that nothing was added
  or lost.
- Don't supplement the script's output with matches you "also noticed"; the script's
  list is the answer.
