---
name: now-tz
description: >
  Get the current, correct time in any timezone. Use this skill WHENEVER the user
  asks what time it is, says "now", "right now", "currently", schedules or compares
  times across places, or any task depends on the current date/time in a specific
  location — even if they don't name a timezone explicitly. Never state the current
  time from your own reasoning; the clock is deterministic and must come from code.
---

# now-tz

Agents hallucinate the current time — the classic "it's 3 a.m. in Greenwich" bug,
where the model defaults to UTC or invents a local time. Time is deterministic, so
it must come from the system clock via code, never from you.

## How to use

1. Determine the target timezone as an IANA name (e.g. `Asia/Colombo`,
   `America/New_York`, `Europe/London`). If the user gave a city or country,
   map it to the right IANA zone. If it's genuinely ambiguous, ask.
2. Run the script — do NOT compute, estimate, or convert the time yourself:

   ```bash
   python scripts/now.py --tz "Asia/Colombo"
   ```

3. Report exactly what the script returns: `local_time`, `utc_time`, `utc_offset`,
   `is_dst`, and the abbreviation. Quote the local time as the answer.

## Output

JSON with the local time, the UTC equivalent, the offset, whether DST is active,
and the zone abbreviation.

## Rules

- Never report "now" without an explicit timezone in the answer.
- If the script returns an error (unknown zone), surface it and ask for a valid
  zone — do not guess a "nearby" timezone. A silently wrong timezone is worse
  than no answer.
- For "what's the time difference between X and Y", run the script twice and
  compare the offsets.
