"""Tests for percent — the change/points/of mix-ups and zero-base guards."""
import os
import sys
from decimal import Decimal

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import percent as pc  # noqa: E402


def test_percent_of():
    assert pc.percent_of(15, 200) == Decimal("30")


def test_what_percent():
    assert pc.what_percent(30, 200) == Decimal("15")


def test_percent_change_increase():
    assert pc.percent_change(120, 150) == Decimal("25")


def test_percent_change_decrease_is_negative():
    assert pc.percent_change(150, 120) == Decimal("-20")


def test_percent_change_from_zero_raises():
    with pytest.raises(ValueError):
        pc.percent_change(0, 50)


def test_what_percent_of_zero_raises():
    with pytest.raises(ValueError):
        pc.what_percent(5, 0)


def test_apply_increase():
    assert pc.apply_percent(80, 20) == Decimal("96")


def test_apply_decrease():
    assert pc.apply_percent(80, 20, decrease=True) == Decimal("64")


def test_apply_then_remove_is_not_symmetric():
    # +10% then -10% does NOT return to start — a classic intuition error.
    up = pc.apply_percent(100, 10)            # 110
    down = pc.apply_percent(up, 10, decrease=True)  # 99
    assert down == Decimal("99")


def test_percentage_points_differ_from_change():
    # 40% -> 44%: 4 percentage points, but +10% relative change.
    assert pc.percentage_points(40, 44) == Decimal("4")
    assert pc.percent_change(40, 44) == Decimal("10")


def test_simplify_ratio_basic():
    out = pc.simplify_ratio(18, 24)
    assert out["ratio"] == "3:4"


def test_simplify_ratio_already_lowest():
    assert pc.simplify_ratio(7, 13)["ratio"] == "7:13"


def test_simplify_ratio_decimals():
    # 1.5 : 3 -> 1:2
    assert pc.simplify_ratio("1.5", "3")["ratio"] == "1:2"


def test_simplify_ratio_zero_denominator_raises():
    with pytest.raises(ValueError):
        pc.simplify_ratio(5, 0)


def test_no_float_drift():
    # 0.1% of 1000 should be exactly 1, not 0.9999999...
    assert pc.percent_of("0.1", 1000) == Decimal("1.000")


def test_cli_change(capsys):
    rc = pc.main(["change", "--old", "120", "--new", "150"])
    assert rc == 0
    out = capsys.readouterr().out
    # Decimal division yields "25.00"; numerically 25, exactly as expected.
    assert '"result": "25.00"' in out


def test_cli_zero_base_error_code():
    rc = pc.main(["change", "--old", "0", "--new", "5"])
    assert rc == 2
