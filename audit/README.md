# InsightBench data audit

Checks the data issues described in [INSIGHTBENCH.md](../INSIGHTBENCH.md) against the benchmark's own
files (`insight-bench/` submodule, upstream commit `33c27c1`).

## Process
1. Each issue was first found by reading the task files while adapting the benchmark.
2. `audit/insightbench_check.py` re-counts each one from the files. No LLM is involved, and each
   check states in a comment what result would make its claim false.
3. Quotes from other papers are checked verbatim against the paper's extracted text.

## Results

| # | Claim | Result |
|---|---|---|
| 1 | 13 gold insights are empty strings, across 8 tasks | holds |
| 2 | `flag-36`'s gold is five empty strings, so its best possible score is 0 | holds |
| 3 | Every empty gold insight has text in its source notebook | holds |
| 4 | 31 tasks (flags 47-62 and 80-94) ship one byte-identical table | holds |
| 5 | 22 other tasks reuse a lower-numbered task's table | holds |
| 6 | DataSTORM: 45% of 20 sampled low-scoring gold insights were annotation errors | holds |

**Cause of the empty golds (claims 1-3).** The JSON task files are generated from notebooks by
`insightbench/benchmarks.py` (lines 113-127). It reads each insight cell as JSON and falls back to a
pattern that only matches double-quoted `"insight": "..."`. Cells written with single quotes
(flags 34, 36, 41, 51; 9 insights) and insights computed when the notebook runs (the last insight of
flags 97-100; 4 insights) come out as `""`.

**Independent report (claim 6).** DataSTORM (arXiv 2604.06474, Section 4.1, p. 7): "We conduct an error
analysis by randomly sampling 20 gold-labeled insights with a maximum match score of 0.5. Among these,
we find that 45% stem from annotation errors in the dataset".

## Code and results

| File | What it is |
|---|---|
| `audit/insightbench_check.py` | the checks |
| `results/audit/insightbench_check.txt` | full output |

```
git submodule update --init insight-bench
.venv/bin/python audit/insightbench_check.py
```
Claim 6 needs the paper's text (not stored here): download `arxiv.org/pdf/2604.06474`
(sha256 `4744e647…74ee70`), extract it with `pypdf`, and pass the file as `--datastorm-text`.

## Limits
- **An earlier version of INSIGHTBENCH.md said 18 empty insights.** Its own breakdown added to 13,
  which is what the files show. The count is corrected in this commit.
- **Claim 4 is only that the 31 tasks share a table.** That they are "nothing to find" controls comes
  from reading their gold, and the count of 37 in INSIGHTBENCH.md (these 31 plus flags 95-100) was
  not re-checked by script.
- **`harness/make_subset_insightbench.py` was not re-run or reviewed here.**
