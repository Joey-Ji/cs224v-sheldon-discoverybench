"""DiscoveryBench HMS scorer, ported from eval/new_eval.py with a swappable judge.

Prompts and scoring logic follow run_eval_gold_vs_gen_NL_hypo_workflow. Changes from upstream:
- the judge model is a parameter (upstream hardcodes the retired gpt-4-1106-preview);
- unparseable judge answers score 0 and are flagged, instead of leaking -1 into the product;
- every judge prompt and raw answer is logged.

Usage: python harness/judge.py --results results/claude.jsonl --subset subsets/pilot10.jsonl
       --backend {openai,claude} --model M [--parallel 8]
openai backend: any OpenAI-compatible endpoint via JUDGE_BASE_URL / JUDGE_API_KEY.
claude backend: headless `claude -p` with tools disabled (provisional judge only).
"""
import argparse
import hashlib
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
REPO = PROJECT / "discoverybench"

SYSTEM_EVAL = "You are an AI assistant that helps evaluate a data-driven hypothesis. You are a helpful assistant who is not talkative. You only respond with the exact answer to a query without additional conversation."
SYSTEM_PLAIN = "You are a helpful assistant who is not talkative. You only respond with the exact answer to a query without additional conversation."


class Judge:
    def __init__(self, backend, model, work_root):
        self.backend, self.model, self.work_root = backend, model, work_root
        if backend == "openai":
            from openai import OpenAI
            self.client = OpenAI(base_url=os.environ.get("JUDGE_BASE_URL"), api_key=os.environ.get("JUDGE_API_KEY"))

    def ask(self, system, user, json_mode=False):
        if self.backend == "openai":
            kw = {"response_format": {"type": "json_object"}} if json_mode else {}
            r = self.client.chat.completions.create(model=self.model, temperature=0, top_p=1, max_tokens=250,
                                                    messages=[{"role": "system", "content": system},
                                                              {"role": "user", "content": user}], **kw)
            return r.choices[0].message.content.strip()
        self.work_root.mkdir(parents=True, exist_ok=True)
        out = subprocess.run(["claude", "-p", user, "--system-prompt", system, "--tools", "", "--model", self.model,
                              "--output-format", "json", "--no-session-persistence", "--safe-mode",
                              "--settings", '{"outputStyle":"default"}'],
                             cwd=self.work_root, capture_output=True, text=True, timeout=300)
        return json.loads(out.stdout)["result"].strip()


def parse_json(text):
    text = text.strip().strip("`")
    if text.startswith("json"):
        text = text[4:]
    s = text.find("{")
    try:
        # Decode the first object only; the judge sometimes emits two JSON blocks.
        return json.JSONDecoder().raw_decode(text[s:])[0]
    except (json.JSONDecodeError, ValueError):
        return None


def datasets_json(meta):
    return [{"dataset_description": d["description"],
             "columns": [{"name": c["name"], "description": c["description"]} for c in d["columns"]["raw"]]}
            for d in meta["datasets"]]


def sub_hypotheses(judge, log, meta, hypo, workflow):
    prompt = f"""\
        Given a set of dataset columns, a ground-truth hypothesis, and the analysis workflow used, your task is to extract three dimensions that define the hypothesis: Context, Variables, and Relations. \
        Here are the definitions for these dimensions:
        - Contexts: Boundary conditions that limit the scope of a hypothesis. E.g., “for men over \
        the age of 30”, “in Asia and Europe”. If the context applies to the full dataset, then extract the context from the dataset_descrption.
        - Variables: Known concepts that interact in a meaningful way under a given context to \
        produce the hypothesis. E.g., gender, age, income, or "None" if there is no interacting variable.
        - Relations: Interactions between a given set of variables under a given context to produce \
        the hypothesis. E.g., “quadratic relationship”, “inversely proportional”, piecewise conditionals, \
        or "None" if there is no interacting relationship.
        Make sure to only use the information present in the hypothesis and the workflow. Do not add any new information. \
        For each dimension, be specific, and do not omit any important details.

        Here is the metadata for the task:
        ```json
        {{
        "datasets": {datasets_json(meta)},
        "hypothesis": "{hypo}",
        "workflow": "{workflow}"
        }}
        ```

        Return your answer as a JSON object in the following format:
        ```json
        {{
        "sub_hypo": [
            {{
                "text": the hypothesis in natural language,
                "context": a short text description of the context of the hypothesis,
                "variables": a list of columns involved in the hypothesis,
                "relations": a short text description of the relationship between the variables of the hypothesis
            }},
            ...
        ]
        }}```
        """
    raw = judge.ask(SYSTEM_PLAIN, prompt)
    log.append({"step": "sub_hypo", "raw": raw})
    parsed = parse_json(raw)
    subs = (parsed or {}).get("sub_hypo") or []
    return subs or [{"text": hypo, "context": "None", "variables": [], "relations": ""}]


def context_match(judge, log, gold, pred):
    if gold.get("context", "") == pred.get("context", ""):
        return True
    if "None" in [gold.get("context"), pred.get("context")]:
        return False
    prompt = f"""\
        Given a gold hypothesis, a gold context, a predicted hypothesis, and a predicted context, your task is \
        to determine if the predicted context semantically matches the ground-truth context. \
        Here is the definition for Context: Boundary conditions that limit the scope of a sub-hypothesis. E.g., “for men over the age of 30”, “in Asia and Europe”. If the context applies to the full dataset, then the context is derived from the dataset_descrption. \
        If the predicted context matches the gold context, return true, otherwise return false.
        If both gold and predicted hypotheses are defined over the context of the full dataset, then also return true.

        Here is the metadata for the task:
        ```json
        {{
            "gold_hypothesis": "{gold['text']}",
            "gold_context": "{gold.get('context', '')}",
            "predicted_hypothesis": "{pred['text']}",
            "predicted_context": "{pred.get('context', '')}"
        }}
        ```

        Return your answer as a JSON object in the following format:
        ```json
        {{
            "match": true or false
        }}
        ```"""
    raw = judge.ask(SYSTEM_PLAIN, prompt)
    log.append({"step": "context", "raw": raw})
    return bool((parse_json(raw) or {}).get("match", False))


def dimension(judge, log, meta, query, gold_hypo, gen_hypo, gen_workflow, dim):
    if dim == "var":
        question = """\
        Question: For both HypoA and HypoB, what are the different variables found in the hypotheses? \
        Return your answer as a JSON object in the following format:
        ```json
        {{
        "sizeA": num of variables used in HypoA
        "sizeB": num of variables used in HypoB
        "intersection": num of variables common in HypoA and HypoB. Use *fuzzy matching* to determine intersection, accounting for paraphrases or slightly different surface forms
        "explanation": a short text explanation about the variables
        }}```
        Answer:"""
    else:
        question = """\
        Question: Does HypoB exhibit the same relation as HypoA?
        Compare using following example hierarchy of relationships (based on specificity): \
        "there exists a relationship" > "positive relationship" > "positive AND (linear OR quadratic)" > "positive AND linear".
        Options: A) very similar B) similar but general than HypoA C) different
        Return your answer as a JSON object in the following format:
        ```json
        {{
        "answer": one of the options from A) very similar B) similar but general than HypoA C) different
        "explanation": a short text explanation about the relationship comparison
        }}```
        Answer:"""
    prompt = f"""\
        You are going to compare two natural-language hypotheses HypoA and HypoB accompanied with optional workflows: WorkflowA for HypoA and WorkflowB for HypoB. \
        Both the hypotheses answer the natural language query "QUERY" over the dataset(s) described by dataset description(s) and column description(s) below. \
        Compare HypoA and HypoB in terms of three aspects: Contexts, Variables, and Relations. \
        E.g., for the hypothesis "From 1995 to 2009, the number of sandhill cranes around the tundra (Indigilka River) surged by an astounding ~10X":
        * Contexts refer to stratification of the data under which the given hypothesis is True. E.g., "For all women", "From 1995 to 2009".
        * Variables refer to the set of variables (either dependent or independent) that are mentioned in the hypothesis. E.g., number of sandhill cranes, location.
        * Relations refer to the form of relation between the variables. E.g., "surged by ~10x".

        Answer following questions for a given pair of hypotheses, HypoA and HypoB, along with an explanation grounded on the QUERY and the DATASET(S).

        Here is the metadata for the task:
        ```json
        {{
        "datasets": {datasets_json(meta)},
        "query": {query},
        "HypoA": {gold_hypo},
        "WorkflowA": None,
        "HypoB": {gen_hypo},
        "WorkflowB": {gen_workflow}
        }}
        ```

        {question}"""
    raw = judge.ask(SYSTEM_EVAL, prompt, json_mode=True)
    log.append({"step": dim, "raw": raw})
    ans = parse_json(raw)
    if ans is None:
        return None
    if dim == "var":
        try:
            p = ans["intersection"] / ans["sizeB"] if ans["sizeB"] else 0.0
            r = ans["intersection"] / ans["sizeA"] if ans["sizeA"] else 0.0
        except (KeyError, TypeError):
            return None
        return 2 * p * r / (p + r) if p > 0 and r > 0 else 0.0
    a = str(ans.get("answer", "")).strip()
    if a.startswith("A") or "very similar" in a:
        return 1.0
    if a.startswith("B") or "similar but general than HypoA" in a:
        return 0.5
    if a.startswith("C") or "different" in a:
        return 0.0
    return None


def score(judge, task, rec):
    meta = json.loads((REPO / task["metadata_path"]).read_text())
    log, parse_errors = [], 0
    if not rec.get("hypothesis"):
        return {"hms": 0.0, "no_answer": True, "parse_errors": 0, "log": log}
    gold_subs = sub_hypotheses(judge, log, meta, task["gold_hypo"], None)
    gen_subs = sub_hypotheses(judge, log, meta, rec["hypothesis"], rec.get("workflow"))
    covered, total = [], 0.0
    for gen in gen_subs:
        for g_id, gold in enumerate(gold_subs):
            if g_id in covered or not context_match(judge, log, gold, gen):
                continue
            covered.append(g_id)
            # Upstream compares the full hypotheses here, not the matched sub-hypotheses.
            var = dimension(judge, log, meta, task["query"], task["gold_hypo"], rec["hypothesis"], rec.get("workflow"), "var")
            rel = dimension(judge, log, meta, task["query"], task["gold_hypo"], rec["hypothesis"], rec.get("workflow"), "rel")
            parse_errors += (var is None) + (rel is None)
            total += (var or 0.0) * (rel or 0.0)
            break
    recall_context = len(covered) / len(gold_subs)
    mean_acc = total / len(gen_subs)
    return {"hms": recall_context * mean_acc, "recall_context": recall_context, "mean_accuracy": mean_acc,
            "n_gold_sub": len(gold_subs), "n_gen_sub": len(gen_subs), "parse_errors": parse_errors, "log": log}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--results", required=True)
    p.add_argument("--subset", required=True)
    p.add_argument("--backend", choices=["openai", "claude"], required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--work-root", type=Path, required=True)
    p.add_argument("--parallel", type=int, default=8)
    args = p.parse_args()

    judge = Judge(args.backend, args.model, args.work_root)
    tasks = {json.loads(l)["task_id"]: json.loads(l) for l in open(args.subset)}
    recs = [json.loads(l) for l in open(args.results)]
    # Keep the last attempt per (task, run).
    recs = list({(r["task_id"], r["run"]): r for r in recs if r["task_id"] in tasks}.values())
    out = Path(args.results).with_name(Path(args.results).stem + f".scores.{args.model.replace('/', '_')}.jsonl")

    def sha(rec):
        return hashlib.sha256(f"{rec.get('hypothesis')}\n{rec.get('workflow')}".encode()).hexdigest()[:16]

    def go(rec):
        s = score(judge, tasks[rec["task_id"]], rec)
        return {"system": rec["system"], "task_id": rec["task_id"], "run": rec["run"], "judge": args.model,
                "answer_sha": sha(rec), **s}

    # Keep scores already on file without parse errors; judge only the rest, so a rerun after a
    # new seed (or a usage-limit failure) does not pay again for records that are already scored.
    done = {}
    if out.exists():
        for l in open(out):
            r = json.loads(l)
            if not r.get("parse_errors") and r.get("answer_sha"):
                done[(r["task_id"], r["run"], r["answer_sha"])] = r
    keep = {(r["task_id"], r["run"], sha(r)) for r in recs}
    done = {k: v for k, v in done.items() if k in keep}
    todo = [r for r in recs if (r["task_id"], r["run"], sha(r)) not in done]
    print(f"{len(done)} already scored, judging {len(todo)}", flush=True)
    with ThreadPoolExecutor(args.parallel) as ex, open(out, "w") as f:
        for s in done.values():
            f.write(json.dumps(s) + "\n")
        for s in ex.map(go, todo):
            f.write(json.dumps(s) + "\n")
            print(f"{s['task_id']} run{s['run']}: HMS={s['hms']:.3f} parse_errors={s['parse_errors']}", flush=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
