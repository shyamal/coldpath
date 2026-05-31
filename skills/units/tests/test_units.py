"""Tests for units — exact factors and the affine-temperature trap."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import units as u  # noqa: E402


def approx(a, b, tol=1e-9):
    return math.isclose(a, b, rel_tol=tol, abs_tol=tol)


def test_km_to_mi_exact():
    r = u.convert(100, "km", "mi")["result"]
    assert approx(r, 100000 / 1609.344)


def test_mi_to_km_roundtrip():
    km = u.convert(26.2, "mi", "km")["result"]
    back = u.convert(km, "km", "mi")["result"]
    assert approx(back, 26.2)


def test_temperature_freezing_point():
    # 0 C == 32 F  (the affine offset matters).
    assert approx(u.convert(0, "c", "f")["result"], 32.0)


def test_temperature_body_temp():
    assert approx(u.convert(37, "c", "f")["result"], 98.6)


def test_temperature_oven_350f():
    # 350 F -> ~176.667 C
    assert approx(u.convert(350, "f", "c")["result"], (350 - 32) * 5 / 9)


def test_temperature_absolute_zero_kelvin():
    assert approx(u.convert(0, "k", "c")["result"], -273.15)


def test_temperature_is_not_linear_factor():
    # If someone wrongly treated F as a factor, 100C would map to 100*1.8=180,
    # not the correct 212. Lock the correct value.
    assert approx(u.convert(100, "c", "f")["result"], 212.0)


def test_lb_to_kg():
    assert approx(u.convert(5, "lb", "kg")["result"], 5 * 453.59237 / 1000)


def test_mph_to_kmh():
    assert approx(u.convert(60, "mph", "kmh")["result"], 96.56064)


def test_data_kib_vs_kb():
    # 1 KiB = 1024 bytes, 1 KB = 1000 bytes; they must differ.
    kib = u.convert(1, "kib", "byte")["result"]
    kb = u.convert(1, "kb", "byte")["result"]
    assert kib == 1024 and kb == 1000


def test_same_unit_is_identity():
    assert u.convert(42, "m", "m")["result"] == 42


def test_incompatible_dimensions_raise():
    with pytest.raises(ValueError):
        u.convert(1, "km", "kg")


def test_temperature_vs_length_incompatible():
    with pytest.raises(ValueError):
        u.convert(1, "c", "m")


def test_unknown_unit_raises():
    with pytest.raises(ValueError):
        u.convert(1, "smoot", "m")


def test_cli_round(capsys):
    rc = u.main(["--value", "100", "--from", "km", "--to", "mi", "--round", "3"])
    assert rc == 0
    assert "62.137" in capsys.readouterr().out


def test_cli_incompatible_returns_error_code():
    rc = u.main(["--value", "1", "--from", "kg", "--to", "m"])
    assert rc == 2
