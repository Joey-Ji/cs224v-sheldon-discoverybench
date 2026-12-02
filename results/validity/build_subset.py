"""Combine the three audit batches into a validity table and the valid evaluation subset."""
import json, collections, statistics as st
rows = {}
for k in (1, 2, 3):
    for l in open(f"results/validity/batch{k}.jsonl"):
        r = json.loads(l); rows[r["task_id"]] = r
cons = json.load(open("results/analysis_nov21/consistency.json"))["per_task"]
pt = json.load(open("results/analysis_nov16/pertask.json"))
main = {json.loads(l)["task_id"]: json.loads(l) for l in open("subsets/main60.jsonl")}
LEAK = {"nls_ses-10-2", "requirements_engineering_for_ML_enabled_systems-0-0"}  # query states gold numbers
table = []
for t in main:
    r = rows[t]; v = r["verdict"]
    nd = cons.get(t, {}).get("nodata_opus_main60", [])
    cc = cons.get(t, {}).get("claude_code_opus_main60", [])
    shortcut = bool(nd) and st.mean(nd) >= 0.5
    table.append({"task_id": t, "domain": main[t]["domain"], "verdict": v,
                  "valid": v.startswith("reproducible") and t not in LEAK,
                  "nodata_shortcut": shortcut,
                  "nodata_mean": round(st.mean(nd), 3) if nd else None,
                  "claude_code_mean": round(st.mean(cc), 3) if cc else None,
                  "in_run20": t in pt, "note": r.get("notes", "")})
json.dump(table, open("results/validity/validity_table.json", "w"), indent=1)
valid = [x for x in table if x["valid"]]
hard = [x for x in valid if not x["nodata_shortcut"]]
print("verdicts:", collections.Counter(x["verdict"].split(" ")[0] for x in table))
print("valid:", len(valid), " valid & not no-data shortcut:", len(hard))
print("valid by domain:", collections.Counter(x["domain"] for x in valid))
def m(xs, k): xs = [x[k] for x in xs if x[k] is not None]; return round(st.mean(xs), 3) if xs else None
for name, s in [("all60", table), ("valid", valid), ("valid_hard", hard), ("invalid", [x for x in table if not x["valid"]])]:
    print(f"{name:11s} n={len(s):2d} nodata_opus={m(s,'nodata_mean')} claude_code_opus={m(s,'claude_code_mean')}")
# the 20 tasks SHELDON ran on (3-pass means)
for name, s in [("run20", [x for x in table if x["in_run20"]]), ("run20_valid", [x for x in valid if x["in_run20"]]), ("run20_valid_hard", [x for x in hard if x["in_run20"]])]:
    ids = [x["task_id"] for x in s]
    if not ids: continue
    print(f"{name:17s} n={len(ids):2d}", {k: round(st.mean(pt[i][k] for i in ids), 3) for k in ["sheldon_final","sheldon_prior","nodata_sonnet46","nodata_opus55","claude_code"]})
open("subsets/valid.jsonl","w").write("".join(json.dumps(main[x["task_id"]])+"\n" for x in valid))
open("subsets/valid_hard.jsonl","w").write("".join(json.dumps(main[x["task_id"]])+"\n" for x in hard))
print("valid run20 ids:", [x["task_id"] for x in valid if x["in_run20"]])
