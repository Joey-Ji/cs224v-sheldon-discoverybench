"""Per task: HMS of SHELDON's final answer vs its best candidate, to split generation from selection failures.

Usage: python harness/candidates_report.py <candidates.jsonl> <candidate_scores.jsonl> <final_scores.jsonl> [final_run]
"""
import json
import sys

cands, cand_scores, final_scores = sys.argv[1:4]
final_run = int(sys.argv[4]) if len(sys.argv) > 4 else 0

meta = {(c["task_id"], c["run"]): c for c in map(json.loads, open(cands))}
final = {s["task_id"]: s["hms"] for s in map(json.loads, open(final_scores)) if s["run"] == final_run}
best = {}
for s in map(json.loads, open(cand_scores)):
    c = meta[(s["task_id"], s["run"])]
    if s["task_id"] not in best or s["hms"] > best[s["task_id"]][0]:
        best[s["task_id"]] = (s["hms"], c["candidate"], c["status"])

print(f"{'task':<46} {'final':>6} {'best':>6}  best_cand")
rows = []
for t in sorted(best):
    b, cid, st = best[t]
    f = final.get(t, float("nan"))
    rows.append((f, b))
    print(f"{t[:46]:<46} {f:6.3f} {b:6.3f}  {cid} ({st})")
n = len(rows)
print(f"\nmean final {sum(f for f, _ in rows) / n:.3f} | mean best-candidate (oracle selection) {sum(b for _, b in rows) / n:.3f}")
print(f"tasks where best candidate beats final by >0.05: {sum(b - f > 0.05 for f, b in rows)}/{n}")
print(f"tasks where no candidate scores >0.05 (generation failure): {sum(b <= 0.05 for _, b in rows)}/{n}")
