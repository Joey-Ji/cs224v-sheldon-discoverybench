"""Deterministic anomaly scan over the DiscoveryBench test CSVs. No LLM, fixed thresholds.

Usage: python audit/anomaly_scan.py discoverybench/discoverybench/real/test results/audit/anomaly_flags.csv

Each flag is a candidate for a human to look at, not a confirmed error.
  format      file is not comma-separated despite the .csv name
  spike       a many-valued numeric column where one exact value holds >= 20% of rows
  group_gap   that value's share differs by >= 15 points between groups of a category column
  drift       same-named columns for different years where a group's share of that value
              moves by >= 15 points between years
  sentinel    an isolated extreme code (-1..-9, -99, -999, 99, 999, 9999 ...) in >= 1% of rows
  missing     >= 30% of a column is empty
  miss_gap    emptiness differs by >= 15 points between groups
  duplicate   two numeric columns correlate at |r| > 0.999
  dup_rows    >= 1% of rows are exact duplicates
  coverage    (World Bank wide files) a series has < 10 years of values for a country group
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SPIKE, GAP, MISSING, SENT_SHARE, MIN_DISTINCT = 0.20, 0.15, 0.30, 0.01, 20
SENTINELS = {-1, -2, -3, -4, -5, -7, -8, -9, -99, -999, -9999, 99, 999, 9999, 99999}
YEAR = re.compile(r"(19|20)\d\d")


def read(path):
    df = pd.read_csv(path, low_memory=False)
    if df.shape[1] == 1:
        return pd.read_csv(path, sep=None, engine="python"), "not comma-separated"
    return df, None


def group_cols(df):
    return [c for c in df.columns if 2 <= df[c].nunique(dropna=True) <= 6 and len(df) >= 100]


def shares(df, col, value, by):
    g = df.groupby(by, observed=True)[col]
    out = g.apply(lambda s: (s == value).mean()) if value is not None else g.apply(lambda s: s.isna().mean())
    return out[g.size() >= 30]


def fmt(s):
    return ", ".join(f"{k}={v:.0%}" for k, v in s.items())


def scan_table(df, flags):
    num = [c for c in df.select_dtypes("number").columns if not re.search(r"^(unnamed|id\b|case id)", c, re.I)]
    cats = group_cols(df)
    spikes = {}
    for c in num:
        s = df[c].dropna()
        if len(s) and df[c].isna().mean() >= MISSING:
            flags.append(("missing", c, f"{df[c].isna().mean():.0%} empty"))
        if df[c].isna().any():
            for by in cats:
                if by != c:
                    sh = shares(df, c, None, by)
                    if len(sh) > 1 and sh.max() - sh.min() >= GAP:
                        flags.append(("miss_gap", c, f"empty by {by}: {fmt(sh)}"))
        if s.nunique() < MIN_DISTINCT:
            continue
        top, share = s.value_counts().index[0], s.value_counts(normalize=True).iloc[0]
        if share >= SPIKE:
            spikes[c] = top
            flags.append(("spike", c, f"value {top:g} is {share:.0%} of rows"))
            for by in cats:
                sh = shares(df, c, top, by)
                if len(sh) > 1 and sh.max() - sh.min() >= GAP:
                    flags.append(("group_gap", c, f"share of {top:g} by {by}: {fmt(sh)}"))
        for v in sorted(SENTINELS & set(s.unique())):
            rest = s[s != v]
            edge = len(rest) and (v < rest.min() or v > rest.max())
            if edge and (s == v).mean() >= SENT_SHARE and abs(v - rest.median()) > 3 * (rest.std() or 1):
                flags.append(("sentinel", c, f"value {v:g} in {(s == v).mean():.0%} of rows, outside the rest"))
    # The same measure in several years: does the spike's share move for some group?
    fam = {}
    for c in spikes:
        if YEAR.search(c):
            fam.setdefault(YEAR.sub("YYYY", c), []).append(c)
    for cols in fam.values():
        cols = sorted(cols)
        for by in cats:
            t = pd.DataFrame({c: shares(df, c, spikes[c], by) for c in cols})
            move = t.max(axis=1) - t.min(axis=1)
            for g in move[move >= GAP].index:
                flags.append(("drift", cols[0] + " .. " + cols[-1],
                              f"share of {spikes[cols[0]]:g} for {by}={g}: " +
                              ", ".join(f"{YEAR.search(c).group()}={t.loc[g, c]:.0%}" for c in cols)))
    wide = df[num].loc[:, [df[c].nunique() >= MIN_DISTINCT for c in num]]
    if 1 < wide.shape[1] <= 80:
        r = wide.corr().abs().values
        for i, j in zip(*np.where(np.triu(r, 1) > 0.999)):
            flags.append(("duplicate", wide.columns[i], f"|r| > 0.999 with {wide.columns[j]}"))
    if df.duplicated().mean() >= 0.01:
        flags.append(("dup_rows", "(all)", f"{df.duplicated().mean():.0%} of rows are exact duplicates"))


def scan_worldbank(df, name, flags):
    years = [c for c in df.columns if YEAR.search(c)]
    for _, row in df.iterrows():
        vals = pd.to_numeric(row[years], errors="coerce")
        if vals.notna().sum() < 10:
            series = row.get("Series Name", name)
            flags.append(("coverage", f"{series} / {row['Country Code']}",
                          f"{vals.notna().sum()} of {len(years)} years have a value"))


def main(root, out):
    rows = []
    for path in sorted(Path(root).glob("*/*.csv")):
        df, note = read(path)
        flags = [("format", "(file)", note)] if note else []
        if "Country Code" in df.columns:
            scan_worldbank(df, path.stem, flags)
        else:
            scan_table(df, flags)
        rows += [(path.parent.name, path.name, *f) for f in flags]
        print(f"{path.parent.name}/{path.name}: {df.shape[0]}x{df.shape[1]}, {len(flags)} flags")
    res = pd.DataFrame(rows, columns=["dataset", "file", "check", "column", "detail"])
    res.to_csv(out, index=False)
    print(f"\n{len(res)} flags\n")
    print(res.groupby(["dataset", "check"]).size().unstack(fill_value=0).to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
