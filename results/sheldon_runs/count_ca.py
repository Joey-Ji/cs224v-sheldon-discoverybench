import json, glob, sys
n = 0
for f in glob.glob(sys.argv[1] + "/traces/*.jsonl"):
    for l in open(f):
        e = json.loads(l)
        n += e.get("kind") == "llm" and e.get("tag", "").startswith("candidate_analysis")
print(n)
