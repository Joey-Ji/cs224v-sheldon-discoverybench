"""Share of candidate-analysis loops that ran the shell, per run dir matching argv[1]."""
import json, collections, glob, sys
for d in sorted(glob.glob(sys.argv[1])):
    loops = collections.defaultdict(list)
    for f in glob.glob(d + "/traces/*.jsonl"):
        for l in open(f):
            e = json.loads(l)
            if e.get("kind") == "llm" and e.get("tag", "").startswith("candidate_analysis"):
                loops[(f, e["tag"].split(".")[1])].append([t.get("name") for t in e.get("tool_use") or []])
    n = len(loops); shell = sum(any("run_shell" in s for s in v) for v in loops.values())
    print(d.split("__")[-2], f"loops={n} with_shell={shell}")
