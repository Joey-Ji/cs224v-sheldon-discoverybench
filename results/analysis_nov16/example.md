## Worked example: how HMS scores one answer

**Task** `introduction_pathways_non-native_plants-0-2` (pilot). System: SHELDON staged, run 0, judge pass 1.

**Query:** "In what way has gardening impacted agriculture as a contributor to non-native flora over the past millennium?"

**Gold:** "Over the past millennium (time periods ranging from before 1500 to 2019), gardening has replaced agriculture as the main contributor to the non-native flora."

**SHELDON answer (trimmed):** "...gardening ... has progressively displaced agriculture and forestry (AgriForest) as the dominant introduction pathway ... share of Gardening increased monotonically from 16.8% to ... 75.2%, while AgriForest declined from 51.4% to ... 6.1%. This shift is driven primarily by an absolute surge in Gardening introductions (18 → ... 397 species) ... overall compositional shift is highly significant (χ² = 230.4, df = 6, p = 6.25 × 10⁻⁴⁷)."

**Step 1: split into sub-hypotheses**
- Gold produces 1 sub: "gardening has replaced agriculture (AgriForest) as the main contributor..."
- The answer produces 3 subs:
  1. Gardening's share rises monotonically and AgriForest's falls.
  2. The shift is driven by an absolute surge in Gardening, not an absolute collapse in AgriForest.
  3. Pathway composition differs across periods (χ² test).

**Step 2: context matching**
- Generated sub 1 vs gold sub 1 returned `{"match": true}`.
- The gold sub is then marked covered, so subs 2 and 3 get no context call. They match nothing.

**Step 3: variable and relation judgments**
These compare the full answer with the full gold, not just the matched sub.
- Var: `sizeA=3, sizeB=4, intersection=3`. The extra variable is "Unintentional pathway (implicit in the chi-square across three pathways)".
  - Precision = 3/4 = 0.75, recall = 3/3 = 1.0
  - F1 = 2(0.75)(1.0)/1.75 = 0.8571
- Rel: "A) very similar", which scores 1.0.

**Step 4: arithmetic**
- context_recall = 1 covered / 1 gold = 1.0
- mean_accuracy = (0.8571 × 1.0) / 3 generated subs = 0.2857
- HMS = 1.0 × 0.2857 = **0.2857**

The stored values are `hms 0.2857142857142857`, `recall_context 1.0`, `mean_accuracy 0.2857142857142857`, `n_gold_sub 1`, `n_gen_sub 3`. My recomputation matches.

**Hypothetical (not scored): the answer is cut to the matched claim only**
- If var and rel came back the same: mean_accuracy = 0.8571 / 1 = 0.8571, so HMS = **0.857**, three times the actual score.
- The extra variable came from the χ² sentence. If removing it gave `sizeB=3`, F1 would be 1.0 and HMS would be **1.0**.

The two extra claims are correct and come from the data, but each one counts as an unmatched sub and divides the score.

Source files:
- /Users/joey/VScode/StanfordCS/CS 224V/project/results/sheldon.sonnet46.jsonl
- /Users/joey/VScode/StanfordCS/CS 224V/project/results/sheldon.sonnet46.scores.claude-sonnet-5-5.jsonl
- /Users/joey/VScode/StanfordCS/CS 224V/project/harness/judge.py (lines 219-237)