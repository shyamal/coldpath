---
name: hashid
description: >
  Compute hashes, checksums, and identifiers correctly: hash text or a file
  (md5/sha1/sha256/sha512), generate a random UUID (v4), generate a deterministic
  UUID (v5) from a name, mint a random token, or validate / compute a Luhn check
  digit. Use this skill WHENEVER a task needs a hash, digest, checksum, UUID, random
  ID, or token — "sha256 of this string", "give me a UUID", "is this card number
  valid". These are pure computation an LLM literally cannot do by hand, so always
  run the script — a hand-written hash is always fabricated.
---

# hashid

A model cannot produce a real SHA-256 or UUID from its head — it will output
plausible-looking hex that is simply wrong. Hashing and ID generation are exact
computations and must run in code.

## How to use

Run the matching subcommand — NEVER hand-write a hash, UUID, or token:

```bash
python scripts/hashid.py hash --text "hello" --algo sha256
python scripts/hashid.py hash --file ./archive.zip --algo sha256   # checksum
python scripts/hashid.py uuid4                                      # random
python scripts/hashid.py uuid5 --name "user@example.com"           # deterministic
python scripts/hashid.py token --bytes 16                          # random token
python scripts/hashid.py luhn-check --number "4539 1488 0343 6467"
python scripts/hashid.py luhn-digit --number "453914880343646"
```

## When to use which

- **sha256** for general integrity/checksums; **md5/sha1** only for legacy
  compatibility (not security). **uuid4** when you want uniqueness; **uuid5** when the
  same input must always map to the same ID (idempotent keys).
- **token** for secrets/API keys (uses a CSPRNG). **luhn** for card/account/IMEI
  checksum validation.

## Rules

- `uuid4` and `token` are random — they change every run; don't expect reproducibility.
- `uuid5` and all hashes are deterministic — identical input gives identical output,
  every time.
- This skill validates checksums; it does NOT judge whether a card is real or active.
