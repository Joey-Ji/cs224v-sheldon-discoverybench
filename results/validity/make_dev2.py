"""Sample a second development pool from DiscoveryBench-real tasks outside main60/pilot10 (seed 20261125).

Excludes any task sharing a metadata file with a valid test task, so the test split stays untouched.
At most 5 tasks per dataset folder. Writes subsets/dev2_pool.jsonl (40 tasks, with gold for auditing).
"""
import csv, json, random, collections
from pathlib import Path
ROOT = Path("discoverybench")
seen, tasks = set(), []
for r in csv.DictReader(open(ROOT / "eval/answer_key_real.csv")):
    rel = Path("discoverybench/real/test") / r["dataset"] / f"metadata_{r['metadataid']}.json"
    meta = json.loads((ROOT / rel).read_text())
    qid = int(r["query_id"])
    q = next(x["question"] for x in meta["queries"][0] if x["qid"] == qid)
    key = (r["dataset"], " ".join(q.lower().split()), " ".join(r["gold_hypo"].lower().split()))
    if key in seen:
        continue
    seen.add(key)
    tasks.append({"task_id": f"{r['dataset']}-{r['metadataid']}-{qid}", "dataset": r["dataset"], "metadata_path": str(rel),
                  "query": q, "domain": meta.get("domain", ""), "gold_hypo": r["gold_hypo"]})
used = {json.loads(l)["task_id"] for s in ("main60", "pilot10") for l in open(f"subsets/{s}.jsonl")}
test_meta = {json.loads(l)["metadata_path"] for l in open("subsets/valid_test.jsonl")}
pool = [t for t in tasks if t["task_id"] not in used and t["metadata_path"] not in test_meta]
rng = random.Random(20261125); rng.shuffle(pool)
per, out = collections.Counter(), []
for t in pool:
    if per[t["dataset"]] < 5 and len(out) < 40:
        per[t["dataset"]] += 1; out.append(t)
with open("subsets/dev2_pool.jsonl", "w") as f:
    for t in out:
        f.write(json.dumps(t) + "\n")
print(len(tasks), "tasks;", len(pool), "eligible;", len(out), "sampled from", len(per), "datasets")
