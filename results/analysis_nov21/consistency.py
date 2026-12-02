"""Run-to-run consistency and no-data shortcut scores per task, from stored judge scores."""
import json, statistics as st, collections, sys
SYSTEMS = {
    "claude_code_opus_main60": "results/claude.main60.scores.claude-sonnet-5-5.jsonl",
    "nodata_opus_main60": "results/nodata.main60.scores.claude-sonnet-5-5.jsonl",
    "claude_code_sonnet46_pilot": "results/claude.sonnet46.scores.claude-sonnet-5-5.jsonl",
    "nodata_sonnet46_pilot": "results/nodata.sonnet46.scores.claude-sonnet-5-5.jsonl",
    "nodata_sonnet46_heldout": "results/nodata.sonnet46.heldout10.scores.claude-sonnet-5-5.jsonl",
}
def load(path):
    d = collections.defaultdict(dict)
    for l in open(path):
        r = json.loads(l)
        d[r["task_id"]][r["run"]] = r["hms"]
    return d
out = {"systems": {}, "per_task": collections.defaultdict(dict)}
for name, path in SYSTEMS.items():
    d = load(path)
    vals = {t: [v[k] for k in sorted(v)] for t, v in d.items()}
    sds = [st.pstdev(v) for v in vals.values()]
    agree = sum(all(x == 0 for x in v) or all(x > 0 for x in v) for v in vals.values())
    out["systems"][name] = {"tasks": len(vals), "runs": max(len(v) for v in vals.values()),
        "mean_hms": round(st.mean(x for v in vals.values() for x in v), 3),
        "mean_task_sd": round(st.mean(sds), 3), "zero_nonzero_agree": agree}
    for t, v in vals.items():
        out["per_task"][t][name] = v
json.dump(out, open("results/analysis_nov21/consistency.json", "w"), indent=1)
for k, v in out["systems"].items(): print(k, v)
