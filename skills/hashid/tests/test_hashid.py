"""Tests for hashid — known vectors, determinism, and randomness guarantees."""
import os
import sys
import uuid as uuidlib

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import hashid as hi  # noqa: E402


def test_sha256_known_vector():
    # Well-known: sha256("abc")
    assert hi.hash_text("abc", "sha256") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")


def test_md5_known_vector():
    assert hi.hash_text("abc", "md5") == "900150983cd24fb0d6963f7d28e17f72"


def test_sha256_empty_string():
    assert hi.hash_text("", "sha256") == (
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")


def test_hash_is_deterministic():
    assert hi.hash_text("repeat me") == hi.hash_text("repeat me")


def test_unknown_algo_raises():
    with pytest.raises(ValueError):
        hi.hash_text("x", "sha999")


def test_hash_file_matches_text(tmp_path):
    f = tmp_path / "f.txt"
    f.write_text("abc", encoding="utf-8")
    assert hi.hash_file(str(f), "sha256") == hi.hash_text("abc", "sha256")


def test_uuid4_is_valid_and_version_4():
    u = hi.uuid4()
    parsed = uuidlib.UUID(u)
    assert parsed.version == 4


def test_uuid4_is_random():
    assert hi.uuid4() != hi.uuid4()


def test_uuid5_is_deterministic():
    a = hi.uuid5("user@example.com")
    b = hi.uuid5("user@example.com")
    assert a == b


def test_uuid5_differs_by_name():
    assert hi.uuid5("alice") != hi.uuid5("bob")


def test_uuid5_version_is_5():
    assert uuidlib.UUID(hi.uuid5("x")).version == 5


def test_token_length_and_randomness():
    t = hi.random_token(16)
    assert len(t) == 32  # hex => 2 chars per byte
    assert hi.random_token(16) != hi.random_token(16)


def test_token_zero_bytes_raises():
    with pytest.raises(ValueError):
        hi.random_token(0)


def test_luhn_valid_true():
    # A standard Luhn-valid test number.
    assert hi.luhn_valid("4539148803436467") is True


def test_luhn_valid_false():
    assert hi.luhn_valid("4539148803436460") is False


def test_luhn_ignores_spaces():
    assert hi.luhn_valid("4539 1488 0343 6467") is True


def test_luhn_check_digit_completes_number():
    base = "453914880343646"
    d = hi.luhn_check_digit(base)
    assert hi.luhn_valid(base + str(d)) is True


def test_luhn_empty_raises():
    with pytest.raises(ValueError):
        hi.luhn_valid("no digits")


def test_cli_hash(capsys):
    rc = hi.main(["hash", "--text", "abc", "--algo", "sha256"])
    assert rc == 0
    assert "ba7816bf8f01cfea" in capsys.readouterr().out


def test_cli_uuid5_deterministic(capsys):
    hi.main(["uuid5", "--name", "fixed"])
    first = capsys.readouterr().out
    hi.main(["uuid5", "--name", "fixed"])
    second = capsys.readouterr().out
    assert first == second
