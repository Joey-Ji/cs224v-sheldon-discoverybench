# InsightBench: data issues and how this harness handles them

InsightBench ([paper](https://arxiv.org/abs/2407.06423), [repo](https://github.com/ServiceNow/insight-bench))
is vendored as the `insight-bench/` submodule, pinned to upstream
[`33c27c1`](https://github.com/ServiceNow/insight-bench/tree/33c27c1282cb7ed73267d36fb84e27b6ea8aac2b) (2025-10-05).
The [Hugging Face copy](https://huggingface.co/datasets/ServiceNow/insight_bench) has the same files.

All 100 flags are usable. The upstream data has a few problems that change how scores
should be read. None of them is fixed in place: `harness/make_subset_insightbench.py`
keeps every flag and labels it, and keeps the official gold verbatim next to a repaired copy.

## Task files

| File | Contents |
|---|---|
| `subsets/ib_full100.jsonl` | All 100 flags, nothing dropped |
| `subsets/ib_pilot10.jsonl` | 8 planted flags (one per category, the rest by category size) + 2 null controls, seed 224 |
| `subsets/ib_smoke1.jsonl` | flag-13, a single-CSV planted task |

Regenerate with `python harness/make_subset_insightbench.py insight-bench subsets`.

Fields added beyond the upstream JSON:

| Field | Meaning |
|---|---|
| `task_class` | `planted` (63 flags) or `null_control` (37) |
| `duplicate_of` | Lowest-numbered flag sharing this flag's CSV, if any (22 flags) |
| `gold_insights` | Official gold, verbatim from `flag-N.json`; what the paper's scorer reads |
| `gold_insights_notebook` | Official gold with empty entries filled from `flag-N.ipynb` (18 insights in 8 flags) |
| `gold_issues` | Known problems for this flag |
| `paper_difficulty` | 1-4 from the paper's Table 2 (flags 1-30 only; the repo has no difficulty labels) |

## Issues

### 1. About a third of the flags are null controls

Flags 47-62 and 80-94 (31 flags) share one generic incidents CSV, including tasks whose
goal is about expenses, goals or users. Their gold is either a negated trend ("The time to
resolution of incidents is not showing any trends") or a missing-column statement ("There
was no column end_date to conduct any analysis"). Flags 95-100 are variants of flag 1
(same goal and header) whose gold negates flag 1's ("The incidents are equally
distributed across all categories").

The maintainers say these test false positives
([#19](https://github.com/ServiceNow/insight-bench/issues/19)). The paper does not
describe them; its only false-positive experiment is the trend-slope sweep on dataset 2.

Example: [flag-89.json](https://github.com/ServiceNow/insight-bench/blob/33c27c1282cb7ed73267d36fb84e27b6ea8aac2b/data/notebooks/flag-89.json#L5-L7)
asks about repeated expense claims, but
[flag-89.csv](https://github.com/ServiceNow/insight-bench/blob/33c27c1282cb7ed73267d36fb84e27b6ea8aac2b/data/notebooks/csvs/flag-89.csv)
is an incidents table, and the gold
([L57-62](https://github.com/ServiceNow/insight-bench/blob/33c27c1282cb7ed73267d36fb84e27b6ea8aac2b/data/notebooks/flag-89.json#L57-L62))
reads "The analysis could not be completed because the 'processing_time_hours' column was
not found". Its planted twin, flag-42, has the expense data.

**Handling:** kept and labelled `task_class: null_control`. A null control rewards saying
there is no trend, a planted task rewards finding one, so scores should be reported
overall and per class. A CSV shared across categories marks the 31 shared-CSV flags;
95-100 are listed explicitly.

### 2. Many flags reuse another flag's data

22 flags reuse a lower-numbered flag's CSV with a rewritten gold: 63-79 re-annotate 16-31,
32 shares 31's CSV, 96 shares 95's, and 98-100 share 97's. For example, flags 29 and 76 have
the same CSV, but flag 29's first gold insight is "Cost Reduction goals achieve
significantly higher success rates compared to other categories" and flag 76's is "Higher
priority levels tend to have lower average completion rates across all departments."

**Handling:** kept and labelled with `duplicate_of`. Analyses that need independent
datasets can filter on it. The pilot excludes duplicates.

### 3. Upstream extraction leaves 18 gold insights empty

The JSON files are generated from the notebooks by `benchmarks.extract_notebook_info`
([`insightbench/benchmarks.py` L112-127](https://github.com/ServiceNow/insight-bench/blob/33c27c1282cb7ed73267d36fb84e27b6ea8aac2b/insightbench/benchmarks.py#L112-L127)).
That function reads each insight cell with `json.loads` and falls back to a regex that only
matches double-quoted `"insight": "..."`, so two kinds of cell come out as `""`:

- Cells written as single-quoted Python dicts: flags 34 (1 insight), 36 (all 5), 41 (2) and 51 (1).
  Example: [flag-36.json L38-44](https://github.com/ServiceNow/insight-bench/blob/33c27c1282cb7ed73267d36fb84e27b6ea8aac2b/data/notebooks/flag-36.json#L38-L44)
  is five empty strings, while
  [flag-36.ipynb](https://github.com/ServiceNow/insight-bench/blob/33c27c1282cb7ed73267d36fb84e27b6ea8aac2b/data/notebooks/flag-36.ipynb)
  has "Cross-departmental tasks exhibit higher completion percentages and target
  achievements compared to non-cross-departmental tasks." (raw file, line 300).
- Insights written as f-strings, computed when the notebook runs: the last insight of flags 97-100.

An empty gold insight can never be matched, so it caps the insight-level score (flag-36's
best possible official score is 0).

**Handling:** `gold_insights` stays verbatim. `gold_insights_notebook` fills only the empty
entries, reading the cell with `ast.literal_eval` and falling back to the cell's stored
output (which holds the rendered f-string). Every other entry is identical to the
official gold. Every flag has non-empty gold in `gold_insights_notebook`. Report which gold
a score used.

### 4. Descriptions do not always match the CSV

- flag-45's description names expense-table columns (`user`, `ci`, `type`,
  `processed_date`, `source_id`) that its CSV lacks; the CSV is an incidents table with
  `amount`, `department` and `processed_time` added
  ([#22](https://github.com/ServiceNow/insight-bench/issues/22)). The data still supports
  its main gold insights.
- flag-39 has the same kind of mismatch, and several finance descriptions say
  `process_date` where the CSV has `processed_date`.

**Handling:** flag-45 is labelled in `gold_issues`. Agents get the CSV itself, so a wrong
column name in a description cannot mislead them for long. No change otherwise.

### 5. Smaller differences from the paper

- The paper says each dataset has 500 rows; the CSVs have 499-1050, and some user tables
  are tiny (5 rows for flags 14, 15, 61 and 62).
- The paper reports 475 gold insights; the repo has 428.
- Category labels are inconsistent ("Incidents Management.", "Financial Management",
  "Strategic Goal Management", ...). The harness normalises them to seven categories:
  incident, finance, goal, user, asset, asset+user, finance+user.

## Checking that every flag is usable

Every notebook was executed against the CSVs it ships with (on a copy of the data, Python
3.12, pandas 2.1.4, numpy < 2, matplotlib 3.8.4, seaborn 0.13.2, IPython 8.18.1). 91 of
100 run cleanly, including all 37 null controls. The other 9 fail for reasons that do not
affect the task:

| Flags | Error | Cause |
|---|---|---|
| 1, 23 | `ModuleNotFoundError: cba` | Unused import of an internal ServiceNow package |
| 7, 15, 62 | `TypeError: tz must be string...` | matplotlib date-axis quirk in a plotting cell |
| 12 | `KeyError: 'location'` | Intended: the gold says "location is not specified in the dataset" |
| 14 | `NameError: Timestamp` | Notebook `eval()`s a schedule string without importing `Timestamp` |
| 24 | `str - str` on dates | Notebook never converts `processed_date` to datetime |
| 63 | `FileNotFoundError` | Hard-coded absolute path to the same `flag-63.csv` the repo ships |

With pandas 3.x, about 35 notebooks fail on removed APIs (`freq="M"`, stricter dtypes).
That is library drift, not a data problem.
