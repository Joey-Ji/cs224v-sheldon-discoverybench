"""Run SHELDON's claim-check stage (sheldon/methods/sheldon/claimcheck.py) on saved SHELDON runs.

Usage (from the project root, with sheldon/.venv/bin/python):
  python harness/claimcheck_offline.py <sheldon results.jsonl> <out.jsonl> <run_idx>=<sheldon run dir> [...]
  python harness/claimcheck_offline.py --cc <claude code results.jsonl> <out.jsonl>

The stage gets the same inputs it gets live: the task's situation (from SHELDON's DiscoveryBench adapter),
the pre-condense final answer (the run's `finalize` trace event) and the observations, rendered as
`State.render_observation` renders them. --cc is the fairness control: Claude Code has no observations,
so its workflow text stands in for them.
"""
import ast
import asyncio
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT / "sheldon"))
from sheldon.benchmarks.discoverybench import DiscoveryBench  # noqa: E402
from sheldon.core.cache import DiskCache  # noqa: E402
from sheldon.core.llm import LLM  # noqa: E402
from sheldon.methods.sheldon.claimcheck import check_claims  # noqa: E402

CC = sys.argv[1] == "--cc"
argv = sys.argv[2:] if CC else sys.argv[1:]
runs_path, out_path = argv[0], argv[1]
run_dirs = {int(k): Path(v) for k, v in (a.split("=", 1) for a in argv[2:])}
bench = DiscoveryBench(str(PROJECT / "discoverybench"))
situations = {t.id: t.payload["situation"] for t in bench.load("test")}
llm = LLM("claude-sonnet-5-5", effort="medium", thinking=False, provider="claude_code", cache=DiskCache(enabled=False))


def render_observation(o):  # same format as State.render_observation
    where = f"region `{o['region']}`" if o.get("region") else "unplaced"
    lines = [f"- [{o['id']}] {o['content']}  [{where}, sources {', '.join(o.get('sources') or []) or '-'}]"]
    for hid, v in (o.get("verdicts") or {}).items():
        lines.append(f"  - {v['relation']} {hid}: {v['why']}")
    return "\n".join(lines)


def inputs(rec):
    if CC:
        return rec["hypothesis"], f"(The analyst's workflow notes; no separate observations were recorded.)\n{rec.get('workflow', '')}"
    final, draft = None, rec["hypothesis"]
    for line in open(run_dirs[rec["run"]] / "traces" / f"{rec['task_id']}.jsonl", errors="replace"):
        if '"kind": "finalize"' in line:
            ans = json.loads(line).get("answer")
            try:
                draft = ast.literal_eval(ans)["hypothesis"]
            except (ValueError, SyntaxError, KeyError, TypeError):
                pass
        elif '"sheldon.final"' in line:
            final = json.loads(line)
    obs = "\n".join(render_observation(o) for o in (final or {}).get("observations", [])) or "(none yet)"
    return draft, obs


async def one(rec, sem):
    async with sem:
        draft, obs = inputs(rec)
        hyp, usage, record = await check_claims(llm, situations[rec["task_id"]], draft, obs)
        return {**rec, "system": rec["system"] + "-claimcheck", "hypothesis": hyp or rec["hypothesis"],
                "original_hypothesis": rec["hypothesis"], "claimcheck": record, "claimcheck_cost_usd": usage.cost_usd}


async def main():
    recs = [json.loads(l) for l in open(runs_path)]
    sem = asyncio.Semaphore(6)
    out = await asyncio.gather(*(one(r, sem) for r in recs))
    with open(out_path, "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")
    print(f"wrote {len(out)} to {out_path}; fallbacks to the original: {sum(not r['claimcheck'].get('hypothesis') for r in out)}; "
          f"cost ${sum(r['claimcheck_cost_usd'] or 0 for r in out):.2f}")


asyncio.run(main())
