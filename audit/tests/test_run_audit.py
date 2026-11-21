"""Calibration tests for audit/run_audit.py on synthetic data with known answers.

Run: .venv/bin/python -m pytest audit/tests
The script must pass these before it is run on real task data (audit/PROTOCOL.md).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_audit as ra  # noqa: E402

YEARS = np.arange(1975, 2016)          # 41 years, as in the World Bank data


def ts_frame(x, y):
    return pd.DataFrame({"year": YEARS[:len(x)], "x": x, "y": y})


def ts_verdict(df, direction="positive"):
    return ra.subset_verdict(ra.time_series(df, "x", "y", direction), "trend")


def assoc_verdict(df, direction="positive", controls=()):
    return ra.subset_verdict(ra.association(df, "x", "y", direction, list(controls)), "spearman")


# ----------------------------------------------------------------------------- time series

def test_ts_real_effect_reproduces():
    rng = np.random.default_rng(0)
    x = rng.normal(size=41)
    assert ts_verdict(ts_frame(x, 2 * x + rng.normal(scale=0.5, size=41)))["verdict"] == "reproduces"


def test_ts_no_effect_unsupported():
    rng = np.random.default_rng(1)
    assert ts_verdict(ts_frame(rng.normal(size=41), rng.normal(size=41)))["verdict"] == "unsupported"


def test_ts_unrelated_trending_series_not_reproduced():
    """Two independent series that both drift upward: Levels is fooled, the primary Trend is not."""
    rng = np.random.default_rng(2)
    t = np.arange(41, dtype=float)
    df = ts_frame(t + rng.normal(scale=2, size=41), t + rng.normal(scale=2, size=41))
    analyses = ra.time_series(df, "x", "y", "positive")
    assert next(a for a in analyses if a["analysis"] == "levels")["outcome"] == "supports"
    assert ra.subset_verdict(analyses, "trend")["verdict"] == "unsupported"


def test_ts_flipped_gold_contradicted():
    rng = np.random.default_rng(3)
    x = rng.normal(size=41)
    df = ts_frame(x, 2 * x + rng.normal(scale=0.5, size=41))
    assert ts_verdict(df, direction="negative")["verdict"] == "contradicted"


def test_ts_too_few_rows_untestable():
    rng = np.random.default_rng(4)
    x = rng.normal(size=5)
    assert ts_verdict(ts_frame(x, x))["verdict"] == "untestable"


# ----------------------------------------------------------------------------- association

def group_frame(seed, shift):
    """Group 1 is shifted by `shift` relative to group 0 on a skewed (lognormal) outcome."""
    rng = np.random.default_rng(seed)
    g = np.repeat([0, 1], 200)
    return pd.DataFrame({"x": g, "y": rng.lognormal(mean=g * shift, sigma=1.0)})


def test_assoc_group_difference_reproduces():
    assert assoc_verdict(group_frame(5, 0.8))["verdict"] == "reproduces"


def test_assoc_flipped_gold_contradicted():
    assert assoc_verdict(group_frame(6, 0.8), direction="negative")["verdict"] == "contradicted"


def test_assoc_no_difference_unsupported():
    assert assoc_verdict(group_frame(7, 0.0))["verdict"] == "unsupported"


def test_assoc_runs_logs_and_controls():
    df = group_frame(8, 0.8).assign(sex=lambda d: np.where(np.arange(len(d)) % 2, "male", "female"))
    analyses = {a["analysis"]: a for a in ra.association(df, "x", "y", "positive", ["sex"])}
    assert analyses["ols_controls"]["outcome"] == "supports"
    assert analyses["logs"]["outcome"] == "supports"          # lognormal y: positive and skewed


def test_assoc_outlier_driven_effect_not_reproduced():
    """No real difference, but a few huge values in group 1. The rank-based primary ignores them."""
    rng = np.random.default_rng(9)
    y = rng.normal(size=400)
    x = np.repeat([0, 1], 200)
    y[-3:] = 200.0
    v = assoc_verdict(pd.DataFrame({"x": x, "y": y}))
    assert v["verdict"] == "unsupported"


# ----------------------------------------------------------------------------- combining and specs

def test_weakest_subset_and_untestable_dropped():
    assert ra.weakest(["reproduces", "unsupported"]) == "unsupported"
    assert ra.weakest(["reproduces", "untestable"]) == "reproduces"
    assert ra.weakest(["untestable"]) == "untestable"


def test_spec_missing_series_untestable(tmp_path):
    rng = np.random.default_rng(10)
    cols = {f"{y} [YR{y}]": rng.normal(size=1) for y in YEARS}
    f = tmp_path / "wb.csv"
    pd.DataFrame({"Country Code": ["LMC"], "Series Code": ["Y1"], **cols}).to_csv(f, index=False)
    spec = {"task_id": "t", "type": "time_series",
            "data": {"source": "worldbank", "files": [str(f)], "subsets": ["LMC"],
                     "series": {"missing": None, "y": "Y1"}},
            "claims": [{"id": "c", "x": "missing", "y": "y", "direction": "positive"}]}
    assert ra.audit(spec)["verdict"] == "untestable"


def test_spec_stack_with_dedupe(tmp_path):
    """Originals repeated once per lab are counted once; replications once per row."""
    f = tmp_path / "t.csv"
    pd.DataFrame({"title": ["a", "a", "b", "b"] * 5, "o": [5.0] * 20,
                  "r": np.linspace(0, 1, 20)}).to_csv(f, index=False)
    spec = {"file": str(f), "stack": {"y": "v", "x": "is_o", "from": [
        {"column": "o", "value": 1, "dedupe": "title"}, {"column": "r", "value": 0}]}}
    df = ra.table_frame(spec)
    assert (df["is_o"] == 1).sum() == 2 and (df["is_o"] == 0).sum() == 20
