#!/usr/bin/env python3
"""hashid: deterministic hashing, checksums, and ID generation.

LLMs cannot compute a hash or a UUID by hand — they confabulate plausible hex. These
are pure computation, so they must run in code. Covers cryptographic-style digests
(sha256, etc.), file checksums, deterministic UUIDv5, random UUIDv4 / tokens, and the
Luhn checksum used by card/account numbers.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import secrets
import sys
import uuid

ALGOS = {"md5", "sha1", "sha256", "sha512"}
# Standard DNS namespace for uuid5 when the caller doesn't supply one.
DEFAULT_NS = uuid.NAMESPACE_DNS


def hash_text(text: str, algo: str = "sha256") -> str:
    if algo not in ALGOS:
        raise ValueError(f"Unknown algorithm {algo!r}; choose from {sorted(ALGOS)}")
    return hashlib.new(algo, text.encode("utf-8")).hexdigest()


def hash_file(path: str, algo: str = "sha256") -> str:
    if algo not in ALGOS:
        raise ValueError(f"Unknown algorithm {algo!r}; choose from {sorted(ALGOS)}")
    h = hashlib.new(algo)
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def uuid4() -> str:
    """Random UUID — different every call."""
    return str(uuid.uuid4())


def uuid5(name: str, namespace: str | None = None) -> str:
    """Deterministic UUID — same namespace+name always yields the same UUID."""
    ns = DEFAULT_NS if namespace is None else uuid.UUID(namespace)
    return str(uuid.uuid5(ns, name))


def random_token(nbytes: int = 16) -> str:
    """URL-safe random token with `nbytes` of entropy."""
    if nbytes <= 0:
        raise ValueError("nbytes must be >= 1")
    return secrets.token_hex(nbytes)


def luhn_valid(number: str) -> bool:
    """Validate a numeric string against the Luhn checksum (cards, IMEIs, etc.)."""
    digits = [int(c) for c in number if c.isdigit()]
    if not digits:
        raise ValueError("no digits in input")
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def luhn_check_digit(number: str) -> int:
    """Return the check digit that makes `number` + digit Luhn-valid."""
    digits = [int(c) for c in number if c.isdigit()]
    if not digits:
        raise ValueError("no digits in input")
    checksum = 0
    parity = (len(digits) + 1) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return (10 - checksum % 10) % 10


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Deterministic hashing and ID generation.")
    sub = p.add_subparsers(dest="cmd", required=True)

    h = sub.add_parser("hash")
    h.add_argument("--text")
    h.add_argument("--file")
    h.add_argument("--algo", default="sha256", choices=sorted(ALGOS))

    u4 = sub.add_parser("uuid4")

    u5 = sub.add_parser("uuid5")
    u5.add_argument("--name", required=True)
    u5.add_argument("--namespace", default=None, help="a UUID to use as namespace")

    tok = sub.add_parser("token")
    tok.add_argument("--bytes", type=int, default=16)

    lv = sub.add_parser("luhn-check")
    lv.add_argument("--number", required=True)

    ld = sub.add_parser("luhn-digit")
    ld.add_argument("--number", required=True)

    args = p.parse_args(argv)
    try:
        if args.cmd == "hash":
            if args.file:
                out = {"algo": args.algo, "hash": hash_file(args.file, args.algo)}
            elif args.text is not None:
                out = {"algo": args.algo, "hash": hash_text(args.text, args.algo)}
            else:
                raise ValueError("provide --text or --file")
        elif args.cmd == "uuid4":
            out = {"uuid": uuid4()}
        elif args.cmd == "uuid5":
            out = {"uuid": uuid5(args.name, args.namespace)}
        elif args.cmd == "token":
            out = {"token": random_token(args.bytes)}
        elif args.cmd == "luhn-check":
            out = {"number": args.number, "valid": luhn_valid(args.number)}
        elif args.cmd == "luhn-digit":
            out = {"number": args.number, "check_digit": luhn_check_digit(args.number)}
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
