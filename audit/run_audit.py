"""Stage 2 of the gold audit: test each spec's claims against the task data (see audit/PROTOCOL.md).

Usage: python audit/run_audit.py audit/specs/*.yaml --out results/audit

Deterministic: no LLM calls and no randomness. For each claim and subset, one primary analysis decides
the verdict and the robustness checks can only set a "fragile" flag. Writes one JSON file per task and
prints a summary table.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import yaml
from scipy import stats

ALPHA = 0.05
MIN_ROWS = 10
ORDER = ["contradicted", "unsupported", "reproduces"]          # weakest first
PRIMARY = {"time_series": "trend", "association": "spearman"}


# ----------------------------------------------------------------------------- data loading

def worldbank_long(spec_data):
    """One frame per World Bank spec: columns subset, year, and one column per named series.

    Each series is either a Series Code in the combined file(s) or a path to a one-series file.
    Series mapped to null are left out, so claims that use them come out untestable.
    """
    frames = []
    for name, src in spec_data["series"].items():
        if src is None:
            continue
        if str(src).endswith(".csv"):
            raw = pd.read_csv(src)
        else:
            raw = pd.concat([pd.read_csv(f) for f in spec_data["files"]])
            raw = raw[raw["Series Code"] == src]
        years = [c for c in raw.columns if "[YR" in c]
        long = raw.melt(id_vars=["Country Code"], value_vars=years, var_name="year", value_name=name)
        long["year"] = long["year"].str[:4].astype(int)
        long[name] = pd.to_numeric(long[name], errors="coerce")
        frames.append(long.rename(columns={"Country Code": "subset"}).set_index(["subset", "year"]))
    df = pd.concat(frames, axis=1).reset_index()
    return df[df["subset"].isin(spec_data["subsets"])]


def table_frame(spec_data):
    """Read a table, then apply filter, dedupe, derive and stack, in that order."""
    df = pd.read_csv(spec_data["file"], sep=spec_data.get("sep", ","), low_memory=False)
    if "filter" in spec_data:
        df = df.query(spec_data["filter"], engine="python")
    if "dedupe" in spec_data:
        df = df.drop_duplicates(subset=spec_data["dedupe"])
    for name, expr in spec_data.get("derive", {}).items():
        df[name] = df.eval(expr, engine="python")
    if "stack" in spec_data:
        st, parts = spec_data["stack"], []
        for part in st["from"]:
            p = df.drop_duplicates(subset=part["dedupe"]) if "dedupe" in part else df
            p = p.assign(**{st["y"]: p[part["column"]], st["x"]: part["value"]})
            parts.append(p)
        df = pd.concat(parts, ignore_index=True)
    return df


def subsets_for(spec, claim):
    """Yield (subset name, frame with columns x, y and controls) for a claim."""
    d = spec["data"]
    x, y, controls = claim["x"], claim["y"], claim.get("controls", [])
    if d["source"] == "worldbank":
        df = worldbank_long(d)
        for s in d["subsets"]:
            part = df[df["subset"] == s]
            if x not in part or y not in part:
                yield s, None
                continue
            yield s, part[["year", x, y]].dropna().sort_values("year").reset_index(drop=True)
        return
    df = table_frame(d)
    if "filter" in claim:
        df = df.query(claim["filter"], engine="python")
    if "y_by_subset" in d:
        for s, col in d["y_by_subset"].items():
            yield s, df.assign(**{y: df[col]})[[x, y] + controls].dropna()
    elif "subset_column" in d:
        for s in d["subsets"]:
            yield s, df[df[d["subset_column"]] == s][[x, y] + controls].dropna()
    else:
        yield "all", df[[x, y] + controls].dropna()


# ----------------------------------------------------------------------------- analyses

def outcome(estimate, p, direction):
    if p is None or np.isnan(p) or p >= ALPHA:
        return "neutral"
    sign = 1 if direction == "positive" else -1
    return "supports" if np.sign(estimate) == sign else "contradicts"


def result(name, estimate, p, n, direction):
    return {"analysis": name, "estimate": float(estimate), "p": float(p), "n": int(n),
            "outcome": outcome(estimate, p, direction)}


def skipped(name, reason):
    return {"analysis": name, "outcome": "skipped", "reason": reason}


def ols(y, X, name, direction, x_col):
    """OLS of y on X (with intercept); reports X[x_col]'s coefficient."""
    if len(y) < MIN_ROWS:
        return skipped(name, f"n={len(y)} < {MIN_ROWS}")
    X = sm.add_constant(X.astype(float), has_constant="add")
    fit = sm.OLS(np.asarray(y, dtype=float), X).fit()
    return result(name, fit.params[x_col], fit.pvalues[x_col], len(y), direction)


def corr(fn, a, b, name, direction):
    if len(a) < MIN_ROWS:
        return skipped(name, f"n={len(a)} < {MIN_ROWS}")
    if np.std(a) == 0 or np.std(b) == 0:
        return skipped(name, "constant input")
    r, p = fn(a, b)
    return result(name, r, p, len(a), direction)


def time_series(df, x, y, direction):
    """Primary: trend. Robustness: levels, differences, lag 5, lag 10."""
    out = [ols(df[y], df[[x, "year"]], "trend", direction, x),
           corr(stats.pearsonr, df[x], df[y], "levels", direction)]
    consecutive = df["year"].diff() == 1
    out.append(corr(stats.pearsonr, df[x].diff()[consecutive], df[y].diff()[consecutive],
                    "differences", direction))
    for k in (5, 10):
        lead = df[["year", y]].assign(year=df["year"] - k).rename(columns={y: "lead"})
        m = df[["year", x]].merge(lead, on="year")
        out.append(ols(m["lead"], m[[x, "year"]], f"lag{k}", direction, x))
    return out


def design(df, x, controls):
    return pd.get_dummies(df[[x] + controls], columns=[c for c in controls if df[c].dtype == object
                                                      or str(df[c].dtype).startswith("str")],
                          drop_first=True)


def association(df, x, y, direction, controls):
    """Primary: Spearman. Robustness: Pearson, OLS with controls, logs, trimmed."""
    df = df.assign(**{x: df[x].astype(float)})
    out = [corr(stats.spearmanr, df[x], df[y], "spearman", direction),
           corr(stats.pearsonr, df[x], df[y], "pearson", direction)]
    base = controls if controls else []
    out.append(ols(df[y], design(df, x, base), "ols_controls", direction, x) if controls
               else skipped("ols_controls", "no controls in spec"))
    if (df[y] > 0).all() and stats.skew(df[y]) > 1:
        out.append(ols(np.log(df[y]), design(df, x, base), "logs", direction, x))
    else:
        out.append(skipped("logs", "Y not all positive, or skewness <= 1"))
    lo, hi = df[y].quantile([0.01, 0.99])
    t = df[(df[y] >= lo) & (df[y] <= hi)]
    out.append(ols(t[y], design(t, x, base), "trimmed", direction, x))
    return out


# ----------------------------------------------------------------------------- verdicts

def subset_verdict(analyses, primary):
    """The primary analysis decides the verdict; robustness checks can only set the fragile flag."""
    p = next(a for a in analyses if a["analysis"] == primary)
    if p["outcome"] == "skipped":
        return {"verdict": "untestable", "fragile": False}
    verdict = {"supports": "reproduces", "contradicts": "contradicted",
               "neutral": "unsupported"}[p["outcome"]]
    checks = [a for a in analyses if a["analysis"] != primary and a["outcome"] != "skipped"]
    agree = sum(a["outcome"] == p["outcome"] for a in checks)
    return {"verdict": verdict, "fragile": bool(checks) and agree < len(checks) / 2}


def weakest(verdicts):
    tested = [v for v in verdicts if v != "untestable"]
    return min(tested, key=ORDER.index) if tested else "untestable"


def audit_claim(spec, claim):
    subsets = []
    for name, df in subsets_for(spec, claim):
        if df is None:
            subsets.append({"subset": name, "verdict": "untestable", "fragile": False,
                            "reason": "required column missing", "analyses": []})
            continue
        if spec["type"] == "time_series":
            analyses = time_series(df, claim["x"], claim["y"], claim["direction"])
        else:
            analyses = association(df, claim["x"], claim["y"], claim["direction"],
                                   claim.get("controls", []))
        subsets.append({"subset": name, **subset_verdict(analyses, PRIMARY[spec["type"]]),
                        "analyses": analyses})
    verdict = weakest([s["verdict"] for s in subsets])
    # A claim is flagged fragile if any tested subset is fragile.
    return {"claim": claim["id"], "verdict": verdict,
            "fragile": any(s["fragile"] for s in subsets if s["verdict"] != "untestable"),
            "subsets": subsets}


def audit(spec):
    claims = [audit_claim(spec, c) for c in spec["claims"]]
    return {"task_id": spec["task_id"], "type": spec["type"],
            "verdict": weakest([c["verdict"] for c in claims]),
            "fragile": any(c["fragile"] for c in claims if c["verdict"] != "untestable"),
            "causal_wording": spec.get("causal_wording", False), "claims": claims,
            "notes": spec.get("notes", [])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("specs", nargs="+")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for path in args.specs:
        spec = yaml.safe_load(open(path))
        res = audit(spec)
        (out / f"{spec['task_id']}.json").write_text(json.dumps(res, indent=1) + "\n")
        flags = " fragile" if res["fragile"] else ""
        print(f"{res['task_id']:46s} {res['verdict']:13s}{flags}")
        for c in res["claims"]:
            for s in c["subsets"]:
                cells = " ".join(f"{a['analysis']}={a['outcome'][:4]}" for a in s["analyses"])
                print(f"    {c['claim']:24s} {str(s['subset']):24s} {s['verdict']:12s} {cells}")


if __name__ == "__main__":
    sys.exit(main())
