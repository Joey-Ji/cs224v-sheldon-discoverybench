import json, collections
from pathlib import Path
R = Path("/Users/joey/VScode/StanfordCS/CS 224V/project/results"); SUF=".scores.claude-sonnet-5-5.jsonl"
def per_task(name, run0=False, tasks=None):
    d = collections.defaultdict(list)
    for p in [R/(name+SUF), R/"judgepasses/p2"/(name+SUF), R/"judgepasses/p3"/(name+SUF)]:
        if p.exists():
            for l in p.read_text().splitlines():
                r = json.loads(l)
                if run0 and r.get("run",0)!=0: continue
                if tasks and r["task_id"] not in tasks: continue
                d[r["task_id"]].append(r["hms"])
    return {k: round(sum(v)/len(v),3) for k,v in d.items()}
out = {}
for split, sub, fin, pri, nds, ndo, cc in [
  ("pilot","pilot10","sheldon.sonnet46-session-prior","sheldon.sonnet46-session-prior.priors","nodata.sonnet46","nodata","claude.sonnet46"),
  ("heldout","heldout10","sheldon.sonnet46-session-prior.heldout10","sheldon.sonnet46-session-prior.heldout10.priors","nodata.sonnet46.heldout10","nodata.main60","claude.main60")]:
    tasks = [json.loads(l)["task_id"] for l in open(f"/Users/joey/VScode/StanfordCS/CS 224V/project/subsets/{sub}.jsonl")]
    F, P, NS, NO, CC = per_task(fin,True), per_task(pri,True), per_task(nds), per_task(ndo, tasks=set(tasks)), per_task(cc, tasks=set(tasks))
    for t in tasks:
        out[t] = dict(split=split, sheldon_final=F.get(t), sheldon_prior=P.get(t), nodata_sonnet46=NS.get(t), nodata_opus55=NO.get(t), claude_code=CC.get(t),
                      files=dict(final=f"results/{fin}.jsonl", prior=f"results/{pri}.jsonl", nodata_sonnet46=f"results/{nds}.jsonl", nodata_opus55=f"results/{ndo}.jsonl", claude_code=f"results/{cc}.jsonl", subset=f"subsets/{sub}.jsonl"))
json.dump(out, open("/private/tmp/claude-501/-Users-joey-VScode-StanfordCS-CS-224V-project/f13c3900-94d7-4178-9710-854de3877e9a/scratchpad/nov17/pertask.json","w"), indent=1)
print(f"{'task':50} {'split':7} {'final':>6} {'prior':>6} {'ndS46':>6} {'ndO55':>6} {'CC':>6}")
for t,v in out.items(): print(f"{t:50} {v['split']:7} {v['sheldon_final']!s:>6} {v['sheldon_prior']!s:>6} {v['nodata_sonnet46']!s:>6} {v['nodata_opus55']!s:>6} {v['claude_code']!s:>6}")
