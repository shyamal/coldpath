"""Tests for rank — tie methods, stable multi-key sort, percentile, scale."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import rank as rk  # noqa: E402


def _ranks(values, **kw):
    return [r["rank"] for r in rk.rank_values(values, **kw)]


def test_competition_ties_skip():
    # 90, 90, 80 descending -> 1, 1, 3
    assert _ranks([90, 90, 80]) == [1, 1, 3]


def test_dense_ties_no_skip():
    assert _ranks([90, 90, 80], method="dense") == [1, 1, 2]


def test_ordinal_unique_ranks_by_input_order():
    assert _ranks([90, 90, 80], method="ordinal") == [1, 2, 3]


def test_rank_preserves_input_order():
    out = rk.rank_values([50, 100, 75])
    assert [r["value"] for r in out] == [50, 100, 75]
    assert [r["rank"] for r in out] == [3, 1, 2]


def test_rank_ascending():
    assert _ranks([10, 20, 30], descending=False) == [1, 2, 3]


def test_competition_complex():
    # 100, 90, 90, 90, 80 -> 1, 2, 2, 2, 5
    assert _ranks([100, 90, 90, 90, 80]) == [1, 2, 2, 2, 5]


def test_top_n():
    assert rk.top_n([5, 1, 9, 3, 7], 3) == [9, 7, 5]


def test_top_n_more_than_available():
    assert rk.top_n([2, 1], 10) == [2, 1]


def test_top_n_negative_raises():
    with pytest.raises(ValueError):
        rk.top_n([1, 2], -1)


def test_percentile_median():
    assert rk.percentile([1, 2, 3, 4, 5], 50) == 3.0


def test_percentile_interpolated():
    # 90th percentile of 1..10 via linear interpolation = 9.1
    assert abs(rk.percentile(list(range(1, 11)), 90) - 9.1) < 1e-9


def test_percentile_bounds_raise():
    with pytest.raises(ValueError):
        rk.percentile([1, 2, 3], 150)


def test_percentile_empty_raises():
    with pytest.raises(ValueError):
        rk.percentile([], 50)


def test_unknown_method_raises():
    with pytest.raises(ValueError):
        rk.rank_values([1, 2], method="bogus")


def test_stable_multikey_sort():
    rows = [
        {"dept": "eng", "name": "bob"},
        {"dept": "eng", "name": "amy"},
        {"dept": "sales", "name": "cat"},
    ]
    out = rk.sort_rows(rows, ["dept", "name"])
    assert [r["name"] for r in out] == ["amy", "bob", "cat"]


def test_sort_numeric_column_not_lexicographic():
    rows = [{"n": "2"}, {"n": "10"}, {"n": "1"}]
    out = rk.sort_rows(rows, ["n"])
    # numeric: 1, 2, 10 (not lexicographic 1, 10, 2)
    assert [r["n"] for r in out] == ["1", "2", "10"]


def test_sort_unknown_column_raises():
    with pytest.raises(ValueError):
        rk.sort_rows([{"a": "1"}], ["b"])


def test_large_n_rank_count():
    vals = list(range(10000, 0, -1))  # 10000 distinct
    out = rk.rank_values(vals)
    assert len(out) == 10000
    # largest value (10000, at index 0) is rank 1
    assert out[0]["rank"] == 1


def test_cli_rank(tmp_path, capsys):
    f = tmp_path / "s.txt"
    f.write_text("90\n90\n80\n", encoding="utf-8")
    rc = rk.main(["rank", "--file", str(f), "--method", "competition"])
    assert rc == 0
    assert '"rank": 3' in capsys.readouterr().out
