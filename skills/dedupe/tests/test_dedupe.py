"""Tests for dedupe — correctness, normalization, scale, and set ops."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import dedupe as dd  # noqa: E402


def test_exact_basic_order_preserved():
    out = dd.dedupe_exact(["a", "b", "a", "c", "b"])
    assert out["kept"] == ["a", "b", "c"]
    assert out["removed_count"] == 2


def test_counts_add_up():
    out = dd.dedupe_exact(["x", "x", "y", "z", "z", "z"])
    assert out["input_count"] == out["kept_count"] + out["removed_count"]


def test_case_and_whitespace_normalization():
    out = dd.dedupe_exact(["Hello", "hello", "  hello  ", "HELLO"])
    assert out["kept"] == ["Hello"]
    assert out["removed_count"] == 3


def test_collapse_internal_whitespace():
    out = dd.dedupe_exact(["John  Smith", "John Smith"])
    assert out["kept_count"] == 1


def test_case_sensitive_mode():
    out = dd.dedupe_exact(["A", "a"], casefold=False)
    assert out["kept_count"] == 2


def test_empty_input():
    out = dd.dedupe_exact([])
    assert out["kept"] == [] and out["input_count"] == 0


def test_no_duplicates_keeps_all():
    out = dd.dedupe_exact(["1", "2", "3"])
    assert out["removed_count"] == 0


def test_large_n_performance_and_correctness():
    # 100k items, 1000 distinct -> exactly 1000 kept, deterministic.
    items = [str(i % 1000) for i in range(100_000)]
    out = dd.dedupe_exact(items)
    assert out["kept_count"] == 1000
    assert out["removed_count"] == 99_000
    # first occurrences appear in natural order
    assert out["kept"][:3] == ["0", "1", "2"]


def test_fuzzy_catches_typos():
    out = dd.dedupe_fuzzy(["color", "colour", "different"], threshold=0.8)
    assert out["kept_count"] == 2  # color/colour merge, different stays


def test_fuzzy_threshold_strict_keeps_separate():
    # At a very high threshold, near-misses are NOT merged.
    out = dd.dedupe_fuzzy(["color", "colour"], threshold=0.99)
    assert out["kept_count"] == 2


def test_fuzzy_identical_after_normalization():
    out = dd.dedupe_fuzzy(["Apple", "apple"], threshold=0.9)
    assert out["kept_count"] == 1


def test_ratio_bounds():
    assert dd._ratio("abc", "abc") == 1.0
    assert dd._ratio("abc", "xyz") == 0.0
    assert 0 < dd._ratio("kitten", "sitting") < 1


def test_set_union_dedupes():
    out = dd.set_op(["a", "b"], ["b", "c"], "union")
    assert out["result"] == ["a", "b", "c"]


def test_set_intersection():
    out = dd.set_op(["a", "b", "c"], ["b", "c", "d"], "intersection")
    assert out["result"] == ["b", "c"]


def test_set_difference():
    out = dd.set_op(["a", "b", "c"], ["b"], "difference")
    assert out["result"] == ["a", "c"]


def test_set_difference_normalized():
    out = dd.set_op(["Apple", "Banana"], ["apple"], "difference")
    assert out["result"] == ["Banana"]


def test_unknown_set_op_raises():
    with pytest.raises(ValueError):
        dd.set_op(["a"], ["b"], "symmetric")


def test_cli_exact(tmp_path, capsys):
    f = tmp_path / "items.txt"
    f.write_text("a\nb\na\n", encoding="utf-8")
    rc = dd.main(["--file", str(f)])
    assert rc == 0
    assert '"kept_count": 2' in capsys.readouterr().out


def test_cli_missing_file_b_for_op(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("x\n", encoding="utf-8")
    rc = dd.main(["--file", str(f), "--op", "union"])
    assert rc == 2
