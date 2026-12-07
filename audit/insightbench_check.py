"""Checks the InsightBench data issues reported in INSIGHTBENCH.md against the files. No LLM.

Each check states, before it runs, what would make its claim false.

Usage:
  python audit/insightbench_check.py [--datastorm-text <text extracted from arxiv.org/pdf/2604.06474>]
"""
import argparse
import ast
import hashlib
import json
import re
from pathlib import Path

NB = Path("insight-bench/data/notebooks")
RESULTS = []


def report(cid, claim, ok, evidence):
    RESULTS.append((cid, ok))
    print(f"\n[{cid}] {claim}\n    -> {'HOLDS' if ok else 'FAILS'}")
    for line in evidence:
        print("    " + line)


def flag_no(path):
    return int(re.search(r"flag-(\d+)", path.name).group(1))


def blank(s):
    return not str(s or "").strip()


def empty_golds():
    # 1. FALSE if the number of blank gold insights is not 13, or they are not in 8 tasks.
    # 2. FALSE if flag-36 has any non-blank gold insight.
    empty = {}
    files = sorted(NB.glob("flag-*.json"), key=flag_no)
    for f in files:
        ins = json.load(open(f))["insights"]
        idx = [i for i, s in enumerate(ins) if blank(s)]
        if idx:
            empty[flag_no(f)] = (idx, len(ins))
    total = sum(len(i) for i, _ in empty.values())
    report("1", "13 gold insights are empty strings, across 8 tasks", total == 13 and len(empty) == 8,
           [f"{len(files)} task files; {total} empty insights in {len(empty)} tasks",
            "empty/total per task: " + ", ".join(f"flag-{k} {len(i)}/{t}" for k, (i, t) in empty.items())])
    idx, t = empty.get(36, ([], 0))
    report("2", "flag-36's gold is five empty strings", (len(idx), t) == (5, 5), [f"flag-36: {len(idx)} of {t} empty"])

    # 3. FALSE if, for any empty gold insight, the matching notebook cell is also empty.
    # The JSON is built from the notebook's code cells that start with "{", in order.
    ev, lost = [], 0
    for n, (idx, _) in empty.items():
        cells = [c for c in json.load(open(NB / f"flag-{n}.ipynb"))["cells"]
                 if c["cell_type"] == "code" and "".join(c["source"]).strip().startswith("{")]
        for i in idx:
            src = "".join(cells[i]["source"])
            try:
                text, how = ast.literal_eval(src).get("insight", ""), "single-quoted cell"
            except Exception:
                m = re.search(r"""['"]insight['"]\s*:\s*f?(['"])(.*?)\1\s*[,}]""", src, re.S)
                text, how = (m.group(2) if m else ""), "computed when the notebook runs"
            lost += blank(text)
            ev.append(f"flag-{n} insight {i + 1} ({how}): {str(text)[:90]!r}")
    report("3", "Every empty gold insight has text in its source notebook (lost in the notebook-to-JSON step)",
           lost == 0, ev)


def shared_tables():
    # 4. FALSE if flags 47-62 and 80-94 do not all ship one byte-identical CSV.
    # 5. FALSE if the number of other flags whose CSV is identical to a lower-numbered flag's is not 22.
    groups = {}
    for c in NB.glob("csvs/flag-*.csv"):
        # Only tasks that exist: the folder also holds a flag-125.csv with no task file.
        if re.fullmatch(r"flag-\d+\.csv", c.name) and (NB / f"flag-{flag_no(c)}.json").exists():
            groups.setdefault(hashlib.md5(c.read_bytes()).hexdigest(), []).append(flag_no(c))
    groups = sorted((sorted(g) for g in groups.values() if len(g) > 1), key=lambda g: -len(g))
    generic = set(range(47, 63)) | set(range(80, 95))
    big = groups[0]
    report("4", "31 tasks (flags 47-62 and 80-94) ship one byte-identical table", set(big) == generic,
           [f"largest identical group: {len(big)} tasks: {big}"])
    reuse = sorted(n for g in groups[1:] for n in g[1:])
    report("5", "22 other tasks reuse a lower-numbered task's table", len(reuse) == 22,
           [f"{len(reuse)} tasks: {reuse}", "groups: " + ", ".join(str(g) for g in groups[1:])])


def datastorm(text_path):
    # 6. FALSE if either sentence is not in the PDF text verbatim.
    text = re.sub(r"\s+", " ", re.sub(r"-\n", "", open(text_path).read()))
    quotes = ["randomly sampling 20 gold-labeled insights with a maximum match score of 0.5",
              "we find that 45% stem from annotation errors in the dataset"]
    found = [q in text for q in quotes]
    report("6", "DataSTORM: 45% of 20 sampled low-scoring gold insights were annotation errors",
           all(found), [f"{'found' if f else 'NOT FOUND'}: \"{q}\"" for q, f in zip(quotes, found)])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--datastorm-text")
    args = ap.parse_args()
    empty_golds()
    shared_tables()
    if args.datastorm_text:
        datastorm(args.datastorm_text)
    else:
        print("\n[6] skipped: pass --datastorm-text to check the DataSTORM quotes")
    print("\nSummary:", ", ".join(f"{c}={'holds' if ok else 'FAILS'}" for c, ok in RESULTS))
