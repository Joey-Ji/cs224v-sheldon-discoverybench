# Validity check: nls_raw-3-0 -- adding academic characteristics: SES effect on BA completion shrinks, race effect grows
# nls_raw.csv has NO BA-completion variable; only 'Highest grade completed, 1979' (respondents aged 14-22 then).
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_raw/"
r = pd.read_csv(D + "nls_raw.csv")
d = pd.DataFrame({
    "grade": r["Highest grade completed, 1979"].where(lambda s: s < 90),
    "age": r["Age of respondent, 1979"],
    "race": r["Racial/ethnic cohort, 1979"].map({1: "Black", 2: "Hispanic", 3: "White"}),
    "male": (r["Sex of respondent, 1979"] == 1).astype(int),
    "med": r["Highest grade completed by respondent's mother, 1979"],
    "fed": r["Highest grade completed by respondent's father, 1979"],
    "inc": r["Total net family income, previous calendar year, 1979"],
})
asv = [c for c in r.columns if c.startswith("ASVAB")]
d["asvab"] = r[asv].sum(axis=1, min_count=4)
d["pct"] = 100 * (1 - r["Rank in class last year attended at this school, 1981"] / r["Number of students in class last year attended at this school, 1981"])
z = lambda s: (s - s.mean()) / s.std()
d["SES"] = pd.concat([z(d.med), z(d.fed), z(np.log1p(d.inc.clip(lower=0)))], axis=1).mean(axis=1)
d = d.dropna(subset=["grade", "SES", "asvab", "pct", "race"])
d = d[(d.pct >= 0) & (d.pct <= 100)]
d["asvab_z"] = z(d.asvab); d["pct_z"] = z(d.pct)
d["ba"] = (d.grade >= 16).astype(int)
print("analytic n", len(d), "BA proxy (grade>=16 by 1979) positives", int(d.ba.sum()))
base = "~ SES + C(race, Treatment('White')) + male + age"
acad = base + " + asvab_z + pct_z"
# Natural: logit BA-proxy, without vs with academic characteristics
for lab, f in [("no academics", base), ("with academics", acad)]:
    try:
        m = smf.logit("ba " + f, d).fit(disp=0)
        k = [c for c in m.params.index if c.startswith("SES") or "race" in c]
        print(f"[natural logit {lab}]", {c.split('[')[-1]: round(m.params[c], 3) for c in k})
    except Exception as e:
        print(f"[natural logit {lab}] failed: {e}")
# Alt 1: OLS on highest grade completed in 1979 (continuous attainment) as outcome
for lab, f in [("no academics", base), ("with academics", acad)]:
    m = smf.ols("grade " + f, d).fit()
    k = [c for c in m.params.index if c.startswith("SES") or "race" in c]
    print(f"[alt1 OLS grade {lab}]", {c.split('[')[-1]: round(m.params[c], 3) for c in k})
