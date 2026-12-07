# InsightEval data audit

Checks whether InsightEval's gold answers fit the tables it ships.
InsightEval: [paper](https://aclanthology.org/2026.findings-acl.1729/),
[repo](https://github.com/zhenghaozhu23/InsightEval) at commit `7bf3e16`. The repo has no license, so
it is not vendored here; clone it to run the checks.

## Process
1. The issues were first found by reading the task files while assessing the benchmark.
2. `audit/insighteval_check.py` re-counts each one from the files. No LLM is involved, and each check
   states in a comment what result would make its claim false.
3. The rule for check 1 was fixed before counting. Checks 2-4 were added after seeing its result.

## Results

| # | Claim | Result |
|---|---|---|
| 1 | 14 tasks (80-93) list schema columns that their shipped table lacks | holds |
| 2 | In tasks 7, 8, 9 and 12 the value the gold calls highest is not highest in the shipped table | holds |
| 3 | Those 18 tasks all ship the same byte-identical table (35 tasks share it) | holds |
| 4 | 96 of 100 tables are byte-identical to InsightBench's; the 4 that differ are tasks 7, 8, 9, 12 | holds |

**Check 1, example.** Task 85's description and goal are about a goals table (`department`,
`target_percentage`, `percent_complete`). The shipped file is a generic incidents table with none of
those columns, so the question can't be attempted. Tasks 80-85 expect a goals table and 86-93 an
expenses table.

**Check 2.** The columns exist, but the gold is false on the shipped file:

| Task | Gold | Shipped table |
|---|---|---|
| 7 | "Beth Anglin has a higher average number of incident assignments compared to other agents" | all 5 agents have exactly 100 |
| 8 | "David Loo has raised a significantly higher number of incidents compared to other callers" | all 4 callers have exactly 125 |
| 9 | "The Hardware incidents are significantly higher than others" | all 5 categories have exactly 100 |
| 12 | "The number of Hardware incidents is significantly higher than others" | all 5 categories have exactly 100 |

**Likely cause (checks 3 and 4).** InsightBench ships a table with a planted pattern for tasks 7, 8, 9
and 12. InsightEval ships the generic, pattern-free table for those four instead, while keeping gold
that describes the planted pattern. This is an inference from the files; the repo does not say so.

## Code and results

| File | What it is |
|---|---|
| `audit/insighteval_check.py` | the checks |
| `results/audit/insighteval_check.txt` | full output |

```
git clone https://github.com/zhenghaozhu23/InsightEval /tmp/InsightEval
git -C /tmp/InsightEval checkout 7bf3e16
.venv/bin/python audit/insighteval_check.py --repo /tmp/InsightEval
```
Check 4 also needs a clone of `ServiceNow/insight-bench` (commit `33c27c1`), passed as `--insightbench`.

## Limits
- **Check 2 tests one gold insight per task,** out of 10. Other insights in those tasks may hold.
- **An earlier estimate was "about 18 unscorable tasks".** The pre-set rule finds 14; the other 4 are a
  different problem shown by a different check, so they are reported separately.
- **Not checked:** the remaining 82 tasks' gold, and the paper's scoring code.
