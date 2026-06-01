"""Tests for num-format — the rounding-mode and float-drift traps."""
import os
import sys
from decimal import Decimal

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import numfmt as nf  # noqa: E402


def test_half_up_rounds_2_5_to_3():
    assert nf.round_value("2.5", 0, "half_up") == Decimal("3")


def test_half_even_rounds_2_5_to_2():
    # Banker's rounding: ties go to the even neighbor.
    assert nf.round_value("2.5", 0, "half_even") == Decimal("2")
    assert nf.round_value("3.5", 0, "half_even") == Decimal("4")


def test_half_up_negative():
    assert nf.round_value("-2.5", 0, "half_up") == Decimal("-3")


def test_no_float_drift():
    # 0.1 + 0.2 in float is 0.30000000000000004; Decimal-from-str avoids it.
    assert nf.round_value("0.1", 2) == Decimal("0.10")


def test_round_to_two_places():
    assert nf.round_value("1.005", 2, "half_up") == Decimal("1.01")


def test_truncate_down():
    assert nf.round_value("1.999", 0, "down") == Decimal("1")


def test_ceiling_and_floor():
    assert nf.round_value("1.1", 0, "ceiling") == Decimal("2")
    assert nf.round_value("-1.1", 0, "floor") == Decimal("-2")


def test_sigfig_small_number():
    assert nf.significant_figures("0.00012345", 3) == Decimal("0.000123")


def test_sigfig_large_number():
    assert nf.significant_figures("123456", 2) == Decimal("1.2E+5")


def test_sigfig_zero():
    assert nf.significant_figures("0", 3) == Decimal("0")


def test_sigfig_requires_positive():
    with pytest.raises(ValueError):
        nf.significant_figures("1.23", 0)


def test_format_thousands():
    assert nf.format_number("1234567.891", 2) == "1,234,567.89"


def test_format_negative_thousands():
    assert nf.format_number("-1234567", 0) == "-1,234,567"


def test_format_small_no_grouping():
    assert nf.format_number("42", 0) == "42"


def test_format_keeps_precision_when_no_decimals_given():
    assert nf.format_number("1000.5") == "1,000.5"


def test_format_percent():
    assert nf.format_percent("0.1234", 1) == "12.3%"


def test_format_percent_whole():
    assert nf.format_percent("1", 0) == "100%"


def test_unknown_mode_raises():
    with pytest.raises(ValueError):
        nf.round_value("1.5", 0, "bogus")


def test_non_number_raises():
    with pytest.raises(ValueError):
        nf.round_value("abc", 0)


def test_cli_round(capsys):
    rc = nf.main(["round", "--value", "2.5", "--places", "0", "--mode", "half_up"])
    assert rc == 0
    assert '"result": "3"' in capsys.readouterr().out


def test_cli_bad_value_error_code():
    rc = nf.main(["round", "--value", "notanumber"])
    assert rc == 2
