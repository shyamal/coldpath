"""Tests for currency — fully offline via an injected fake fetcher."""
import os
import sys
from decimal import Decimal

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import convert as cv  # noqa: E402


def fake_fetch(base):
    """Stand-in for the live API, shaped like open.er-api.com's response."""
    tables = {
        "USD": {"result": "success", "time_last_update_utc": "Mon, 01 Jun 2026 00:00:01 +0000",
                "rates": {"USD": 1, "EUR": 0.9, "JPY": 150, "LKR": 295.4, "KWD": 0.307}},
        "EUR": {"result": "success", "time_last_update_utc": "Mon, 01 Jun 2026 00:00:01 +0000",
                "rates": {"EUR": 1, "USD": 1.1111}},
    }
    if base not in tables:
        return {"result": "error", "error-type": "unsupported-code"}
    return tables[base]


def test_same_currency_is_identity_and_no_fetch():
    def boom(base):
        raise AssertionError("should not fetch for same-currency conversion")
    out = cv.convert("100", "USD", "USD", fetcher=boom)
    assert out["converted"] == "100.00"
    assert out["rate"] == "1"
    assert out["source"] == "identity"


def test_basic_conversion_uses_decimal():
    out = cv.convert("100", "USD", "EUR", fetcher=fake_fetch)
    assert out["converted"] == "90.00"
    assert out["rate"] == "0.9"
    assert out["as_of"] == "Mon, 01 Jun 2026 00:00:01 +0000"


def test_zero_decimal_currency_jpy_rounds_to_whole():
    # JPY has no minor unit; result must be a whole number.
    out = cv.convert("10", "USD", "JPY", fetcher=fake_fetch)
    assert out["converted"] == "1500"
    assert "." not in out["converted"]


def test_three_decimal_currency_kwd():
    # Kuwaiti dinar has 3 decimal places.
    out = cv.convert("100", "USD", "KWD", fetcher=fake_fetch)
    assert out["converted"] == "30.700"


def test_half_up_rounding():
    # 1 * 295.4 = 295.40 exactly; check a rounding boundary instead.
    out = cv.convert("0.005", "USD", "EUR", fetcher=fake_fetch)
    # 0.005 * 0.9 = 0.0045 -> rounds half-up to 0.00 (since 0.0045 < 0.005)
    assert out["converted"] == "0.00"


def test_no_float_drift_large_amount():
    out = cv.convert("1000000.10", "USD", "LKR", fetcher=fake_fetch)
    expected = (Decimal("1000000.10") * Decimal("295.4")).quantize(Decimal("0.01"))
    assert out["converted"] == str(expected)


def test_unknown_quote_currency_raises():
    with pytest.raises(ValueError):
        cv.convert("100", "USD", "XYZ", fetcher=fake_fetch)


def test_unknown_base_currency_raises():
    with pytest.raises(ValueError):
        cv.convert("100", "ZZZ", "USD", fetcher=fake_fetch)


def test_network_failure_raises_not_guesses():
    def broken(base):
        raise OSError("network down")
    with pytest.raises(RuntimeError):
        cv.convert("100", "USD", "EUR", fetcher=broken)


def test_invalid_amount_raises():
    with pytest.raises(ValueError):
        cv.convert("not-a-number", "USD", "EUR", fetcher=fake_fetch)
