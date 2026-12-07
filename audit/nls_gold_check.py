"""Do the nls_incarceration golds agree on how to treat the $0 wealth values? No LLM.

Each check states, before it runs, what would make its claim false. Gold numbers are read from
the benchmark's own answer key, not typed in here.

Usage:
  python audit/nls_gold_check.py [--datastorm-text <text extracted from arxiv.org/pdf/2604.06474>]
"""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("discoverybench")
TEST = ROOT / "discoverybench/real/test"
YEARS = ["1985", "1990", "1996"]
COL = "composite_wealth_{}".format
RESULTS = []

# Three ways to treat the data. "duplicate rows dropped" is an alternative that might rescue a gold.
TREATMENTS = {
    "zeros kept": lambda d, c: d,
    "zeros dropped": lambda d, c: d[d[c] != 0],
    "duplicate rows dropped": lambda d, c: d.drop_duplicates(),
}


def report(cid, claim, ok, evidence):
    RESULTS.append((cid, ok))
    print(f"\n[{cid}] {claim}\n    -> {'HOLDS' if ok else 'FAILS'}")
    for line in evidence:
        print("    " + line)


def gini(x):
    x = np.sort(np.asarray(x, float))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def golds_vs_zeros():
    key = pd.read_csv(ROOT / "eval/answer_key_real.csv")
    key = key[key.dataset == "nls_incarceration"].drop_duplicates("metadataid").set_index("metadataid")
    df = pd.read_csv(TEST / "nls_incarceration/nls_incarceration_processed.csv")

    def ginis(race, sex, t):
        g = df[(df.race == race) & (df.sex == sex)]
        return {y: round(gini(TREATMENTS[t](g, COL(y))[COL(y)]), 6) for y in YEARS}

    # 1a. FALSE if any Gini quoted in gold 13 differs from the zeros-kept value at 6 decimals.
    gold = [float(v) for v in re.findall(r"0\.\d{6}", key.gold_hypo[13])]
    got = {t: list(ginis("black", "female", t).values()) for t in TREATMENTS}
    report("1a", "Gold 13-0 (black women's Gini, 3 years) matches exactly only with zeros kept",
           got["zeros kept"] == gold and got["zeros dropped"] != gold,
           [f"gold: {gold}"] + [f"{t}: {v}" for t, v in got.items()])

    # 1b. FALSE if the zeros-kept percentage change is not the gold's, to 2 decimals.
    gold = float(re.search(r"([\d.]+)%", key.gold_hypo[14]).group(1))
    ev, vals = [f"gold: +{gold}%"], {}
    for t in TREATMENTS:
        g = df[(df.race == "black") & (df.sex == "female")]
        a, b = (TREATMENTS[t](g, COL(y))[COL(y)].median() for y in ("1985", "1990"))
        vals[t] = round(float((b / a - 1) * 100), 2)
        ev.append(f"{t}: median {a:g} -> {b:g} = +{vals[t]}%")
    report("1b", "Gold 14-0 (black females' median +X% 1985-1990) matches exactly only with zeros kept",
           vals["zeros kept"] == gold and vals["zeros dropped"] != gold, ev)

    # 1c and 3. FALSE if the white Ginis in gold 15 differ from the zeros-kept values, or if
    # white inequality still rises 1990-1996 once zeros are dropped.
    gold = [float(v) for v in re.findall(r"0\.\d{6}", key.gold_hypo[15])]
    ev, kept, change = [f"gold numbers: {gold}"], [], []
    for sex in ("female", "male"):
        k, d = ginis("white", sex, "zeros kept"), ginis("white", sex, "zeros dropped")
        u = ginis("white", sex, "duplicate rows dropped")
        kept += [k["1990"], k["1996"]]
        change.append(round(d["1996"] - d["1990"], 6))
        ev.append(f"white {sex}: zeros kept {k['1990']} -> {k['1996']} | zeros dropped "
                  f"{d['1990']} -> {d['1996']} | duplicate rows dropped {u['1990']} -> {u['1996']}")
    report("1c", "Gold 15-0's Gini values match exactly with zeros kept", kept == gold, ev)
    report("3", "Gold 15-0's direction (white inequality rises 1990-1996) reverses with zeros dropped",
           all(x < 0 for x in change), [f"change with zeros dropped (female, male): {change}"])

    # 2. FALSE if white median is highest in all 3 years with zeros kept, or is not highest in
    # all 3 years with zeros dropped.
    ev, holds = [f"gold: {key.gold_hypo[10]}"], {}
    for t in TREATMENTS:
        m = pd.DataFrame({y: TREATMENTS[t](df, COL(y)).groupby("race")[COL(y)].median() for y in YEARS})
        holds[t] = bool((m.idxmax() == "white").all())
        ev.append(f"{t}: white highest in every year = {holds[t]}; 1996 medians {m['1996'].to_dict()}")
    report("2", "Gold 10-0 (white median highest from 1985 on) holds only with zeros dropped",
           not holds["zeros kept"] and holds["zeros dropped"], ev)

    z = pd.DataFrame({y: df.groupby("race")[COL(y)].apply(lambda s: (s == 0).mean()) for y in YEARS})
    print("\n    share of $0 values by race and year (processed file):")
    print("    " + z.round(2).to_string().replace("\n", "\n    "))


def dropped_sample():
    # 5. FALSE if no sample group in the raw file is entirely missing 1996 wealth, or if the
    # groups that are do not total 1,643 respondents of one racial cohort.
    raw = pd.read_csv(TEST / "nls_raw/nls_raw.csv")
    sid, race = "Sample ID, 1979 (interview)", "Racial/ethnic cohort, 1979"
    wealth = [c for c in raw.columns if c.startswith("Family net wealth")]
    t = raw.groupby(sid).agg(n=(sid, "size"), cohort=(race, lambda s: s.mode()[0]),
                             **{"missing_" + re.search(r"\d{4}", c).group(): (c, lambda s: round(s.isna().mean(), 2))
                                for c in wealth})
    gone = t[t.missing_1996 == 1.0]
    report("5", "Whole sample groups (1,643 respondents, one racial cohort) have no 1996 wealth value in the raw file",
           int(gone.n.sum()) == 1643 and gone.cohort.nunique() == 1,
           [f"groups fully missing in 1996: {list(gone.index)}, n = {int(gone.n.sum())}, cohort code = "
            f"{sorted(gone.cohort.unique())}", "all sample groups:"] +
           ["  " + line for line in t.to_string().splitlines()])


def datastorm(text_path):
    # 4. FALSE if either sentence is not in the PDF text verbatim.
    text = re.sub(r"\s+", " ", re.sub(r"-\n", "", open(text_path).read()))
    quotes = ["Upon manual inspection of 10 cases, we were unable to verify the computations underlying "
              "the gold labels, and observed that many appear to contain erroneous annotations.",
              "do not include code or intermediate steps explaining how the labels were derived"]
    found = [q in text for q in quotes]
    report("4", "DataSTORM inspected 10 DiscoveryBench cases and could not verify the gold computations",
           all(found), [f"{'found' if f else 'NOT FOUND'}: \"{q}\"" for q, f in zip(quotes, found)])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--datastorm-text")
    args = ap.parse_args()
    golds_vs_zeros()
    dropped_sample()
    if args.datastorm_text:
        datastorm(args.datastorm_text)
    else:
        print("\n[4] skipped: pass --datastorm-text to check the DataSTORM quotes")
    print("\nSummary:", ", ".join(f"{c}={'holds' if ok else 'FAILS'}" for c, ok in RESULTS))
