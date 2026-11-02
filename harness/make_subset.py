"""Build fixed, stratified DiscoveryBench-real test subsets.

Usage: python harness/make_subset.py <discoverybench_repo> <out_dir>
Writes pilot10.jsonl (one task per dataset folder) and main60.jsonl.
"""
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

SEED = 224

repo, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
test_root = repo / "discoverybench" / "real" / "test"
out_dir.mkdir(parents=True, exist_ok=True)

tasks, seen, dropped = [], set(), []
with open(repo / "eval" / "answer_key_real.csv") as f:
    for row in csv.DictReader(f):
        meta_path = test_root / row["dataset"] / f"metadata_{row['metadataid']}.json"
        meta = json.loads(meta_path.read_text())
        qid = int(row["query_id"])
        query = next(q["question"] for q in meta["queries"][0] if q["qid"] == qid)
        task_id = f"{row['dataset']}-{row['metadataid']}-{qid}"
        # Dedupe identical (dataset, query, gold) triples (issue #21).
        key = (row["dataset"], " ".join(query.lower().split()), " ".join(row["gold_hypo"].lower().split()))
        if key in seen:
            dropped.append(task_id)
            continue
        seen.add(key)
        tasks.append({
            "task_id": task_id,
            "dataset": row["dataset"],
            "metadata_path": str(meta_path.relative_to(repo)),
            "query": query,
            "domain": meta.get("domain", ""),
            "gold_hypo": row["gold_hypo"],
        })

by_ds = defaultdict(list)
for t in tasks:
    by_ds[t["dataset"]].append(t)
rng = random.Random(SEED)
for ds in by_ds:
    rng.shuffle(by_ds[ds])


def allocate(n, floor):
    """Largest-remainder allocation proportional to folder size, with a per-folder floor."""
    sizes = {ds: len(v) for ds, v in by_ds.items()}
    alloc = {ds: min(floor, s) for ds, s in sizes.items()}
    rest = n - sum(alloc.values())
    total = sum(sizes.values())
    quotas = {ds: rest * sizes[ds] / total for ds in sizes}
    for ds in sizes:
        alloc[ds] += int(quotas[ds])
    leftover = n - sum(alloc.values())
    for ds in sorted(sizes, key=lambda d: quotas[d] - int(quotas[d]), reverse=True)[:leftover]:
        alloc[ds] += 1
    return {ds: min(a, sizes[ds]) for ds, a in alloc.items()}


pilot = [by_ds[ds][0] for ds in sorted(by_ds)]
main_alloc = allocate(60, 2)
main = [t for ds in sorted(by_ds) for t in by_ds[ds][:main_alloc[ds]]]

for name, subset in [("pilot10", pilot), ("main60", main)]:
    with open(out_dir / f"{name}.jsonl", "w") as f:
        for t in subset:
            f.write(json.dumps(t) + "\n")
print(f"{len(tasks)} tasks after dropping {len(dropped)} duplicates: {dropped}")
print(f"pilot10: {len(pilot)}  main60: {len(main)} {main_alloc}")
