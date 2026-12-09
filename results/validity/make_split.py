"""Seeded dev/test split of the 32 valid tasks, stratified by dataset; tuning (pilot) tasks forced into dev."""
import json, random, collections
SEED = 20261121
valid = [json.loads(l) for l in open("subsets/valid.jsonl")]
pilot = {json.loads(l)["task_id"] for l in open("subsets/pilot10.jsonl")}
by_ds = collections.defaultdict(list)
for r in valid: by_ds[r["dataset"]].append(r["task_id"])
rnd = random.Random(SEED)
dev = sorted(t for t in (r["task_id"] for r in valid) if t in pilot)
pool = []
for ds in sorted(by_ds):                       # one random order per dataset, interleaved so dev draws spread across datasets
    ids = sorted(t for t in by_ds[ds] if t not in pilot); rnd.shuffle(ids); pool.append(ids)
order = [t for i in range(max(map(len, pool))) for ids in pool for t in ids[i:i+1]]
dataset_of = {r["task_id"]: r["dataset"] for r in valid}
for t in order:                                # top up dev to 8, at most 2 per dataset
    if len(dev) >= 8: break
    if sum(dataset_of[d] == dataset_of[t] for d in dev) < 2: dev.append(t)
test = sorted(t for t in dataset_of if t not in dev)
json.dump({"seed": SEED, "dev": sorted(dev), "test": test}, open("subsets/split_valid.json", "w"), indent=1)
for name, ids in (("valid_dev", dev), ("valid_test", test)):
    open(f"subsets/{name}.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in valid if r["task_id"] in ids))
print("dev", len(dev), collections.Counter(dataset_of[t] for t in dev))
print("test", len(test), collections.Counter(dataset_of[t] for t in test))
print("dev ids:", sorted(dev))
