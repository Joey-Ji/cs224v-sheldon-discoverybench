"""Post-hoc check (PROTOCOL.md, Deviation 3): do the World Bank verdicts depend on how education
spending is measured?

Usage: .venv/bin/python audit/metric_check.py

The data gives spending as % of GNI. This reruns the time-series analyses with spending in constant
2015 US$ per person (share x GNI per capita), for Lower Middle Income countries. A shuffle test then
shows how much of the $-per-person result is built in: shuffling the yearly shares removes any real
link while keeping the GNI factor (seed 0, 2,000 shuffles).
"""
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_audit as ra  # noqa: E402

CASES = [("worldbank_education_gdp-1-0", "edu_exp", "gni_pc"),
         ("worldbank_education_gdp_indicators-3-0", "edu_exp", "lfp")]

for task, x, y in CASES:
    spec = yaml.safe_load(open(Path(__file__).parent / "specs" / f"{task}.yaml"))
    d = ra.worldbank_long(spec["data"])
    d = d[d["subset"] == "LMC"].dropna(subset=[x, y, "gni_pc"]).sort_values("year").reset_index(drop=True)
    d["usd_pc"] = d[x] / 100 * d["gni_pc"]
    print(f"{task}: spending -> {y}, LMC, {d.year.min()}-{d.year.max()}")
    for name, col in [("% of GNI", x), ("$ per person", "usd_pc")]:
        res = ra.time_series(d.rename(columns={col: "X"})[["year", "X", y]], "X", y, "positive")
        cells = "  ".join(f"{a['analysis']} {a['outcome'][:4]} (p={a['p']:.1g})"
                          for a in res if a["outcome"] != "skipped")
        print(f"  {name:13s} {cells}")
    rng = np.random.default_rng(0)
    null = [stats.pearsonr(rng.permutation(d[x].values) / 100 * d["gni_pc"], d[y])[0] for _ in range(2000)]
    print(f"  levels r($ per person, {y}) = {stats.pearsonr(d['usd_pc'], d[y])[0]:.2f}; "
          f"with shares shuffled: 95% range {np.percentile(null, 2.5):.2f} to {np.percentile(null, 97.5):.2f}\n")
