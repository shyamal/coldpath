"""Tests for extract — validation rejects malformed hits; counts are exact."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import extract as ex  # noqa: E402


def test_emails_basic():
    out = ex.extract("emails", "ping a@b.com and c.d@e.co.uk please")
    assert out["matches"] == ["a@b.com", "c.d@e.co.uk"]
    assert out["count"] == 2


def test_emails_dedupe():
    out = ex.extract("emails", "x@y.com x@y.com")
    assert out["matches"] == ["x@y.com"]


def test_urls():
    text = "see https://example.com/path and http://a.org."
    out = ex.extract("urls", text)
    assert "https://example.com/path" in out["matches"]
    assert "http://a.org" in out["matches"]


def test_ipv4_validation_rejects_out_of_range():
    out = ex.extract("ipv4", "good 10.0.0.1 bad 999.1.1.1 and 256.0.0.1")
    assert out["matches"] == ["10.0.0.1"]


def test_ipv4_without_validation_keeps_garbage():
    out = ex.extract("ipv4", "999.1.1.1", validate=False)
    assert out["matches"] == ["999.1.1.1"]


def test_dates_validation_rejects_fake_dates():
    out = ex.extract("dates", "real 2026-02-28 fake 2026-02-30 fake 2026-13-01")
    assert out["matches"] == ["2026-02-28"]


def test_dates_accepts_leap_day():
    out = ex.extract("dates", "2028-02-29")
    assert out["matches"] == ["2028-02-29"]


def test_numbers_with_commas_and_decimals():
    out = ex.extract("numbers", "items: 1,234 and 5.5 and -42")
    assert "1,234" in out["matches"]
    assert "5.5" in out["matches"]
    assert "-42" in out["matches"]


def test_unknown_kind_raises():
    with pytest.raises(ValueError):
        ex.extract("ssn", "whatever")


def test_pattern_named_groups():
    out = ex.extract_pattern(r"ORD-(?P<id>\d+)", "ORD-12 ORD-34")
    assert out["matches"] == [{"id": "12"}, {"id": "34"}]


def test_pattern_plain():
    out = ex.extract_pattern(r"\bcat\b", "cat cat dog")
    assert out["count"] == 1  # deduped


def test_pattern_invalid_regex_raises():
    with pytest.raises(ValueError):
        ex.extract_pattern(r"(unclosed", "text")


def test_no_matches_is_empty_not_invented():
    out = ex.extract("emails", "there are no addresses here")
    assert out["count"] == 0
    assert out["matches"] == []


def test_cli_text(capsys):
    rc = ex.main(["--kind", "ipv4", "--text", "10.0.0.1 and 300.1.1.1"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "10.0.0.1" in out and "300.1.1.1" not in out


def test_cli_invalid_pattern_error_code():
    rc = ex.main(["--pattern", "(bad", "--text", "x"])
    assert rc == 2
