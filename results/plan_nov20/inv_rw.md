RELATED-WORK MAP (fetched 2026-11-20). "Opened" = fetched with WebFetch; "snippet" = only seen in WebSearch results, not opened. Anything from memory is marked UNVERIFIED. I read the context file and did not touch project files.

**Bottom line**
- (a) The realistic quick alternative is QRData, or DSGym's QRData-Verified and DAEval-Verified. They are exact-match (numeric ±3% or multiple choice), so no LLM judge is needed. Cost is Claude Code subscription time, not SHELDON credit. Cost of running SHELDON on them was not checked.
- (b) InsightEval is a real, checkable-in-part benchmark, but its gold is LLM-generated and incomplete (details below). My call: do not adopt it as the main benchmark; cite it as a critique of InsightBench.
- Two independent papers corroborate our DiscoveryBench findings (no-data ties; golds not reproducible).

**Core items**

1. **DiscoveryBench** (Majumder et al., ICLR 2025). Opened: https://arxiv.org/html/2407.01725v1
   - 264 real tasks (25 train, 239 test) plus 903 synthetic.
   - HMS = ctxF1 × mean(varF1 × relacc). relacc is 100 for exact, 50 for "broader than the gold relationship but encompasses it", 0 otherwise. Judge is "gpt-4-preview-0125".
   - Its NoDataGuess baseline "measure[s] LLM's memorization". Llama-3 scored 11.5, close to its with-data scores. The paper does no further contamination analysis.
   - Ties to us: matches the "no-data ties agent" and "judge rewards vague agreement" (the 0.5 broader-relation credit) findings.

2. **DSGym** (Stanford/Together, ICML 2026). Opened: https://arxiv.org/html/2601.16344v1
   - Shortcut filter: five frontier LLMs answer without the data. A task is dropped if at least 3 of 5 are correct.
   - Its Figure 3 shortcut analysis includes DiscoveryBench. The text says "DAEval and DiscoveryBench show only 86.8% and 44.4% drops, respectively", i.e. withholding data cost DiscoveryBench only 44.4% of its performance.
   - DiscoveryBench is NOT in the DSGym task suite (the opened text gives no reason). Suites are DAEval-Verified, QRData-Verified, DABStep, MLEBench-Lite, DSBio (90 tasks), and DSPredict.
   - Analysis tasks use exact-match with numeric tolerance. Post-filter per-suite counts were not in the text I read.
   - Ties to us: independent confirmation of the no-data problem. It supports our post-hoc exclusion of flawed tasks if we frame it as a filter.

3. **DataSTORM** (Liu, Jiang, Farook, Sanchez, Pena, Lam; Stanford, Apr 2026). Opened: https://arxiv.org/html/2604.06474
   - A Planner/Executor agent explores in layers over SQL databases. It keeps an "insight bank" and a "thesis" that carry from layer to layer.
   - It computes per-column summary statistics for each query result. I found no "tree of summaries" in the text I read.
   - The author list contains no "George". UNVERIFIED which paper the mentor meant, or whether it is this one. Ask Harshit.
   - Appendix D says DiscoveryBench was excluded: "the dataset does not fully release the data required for evaluation", and "Upon manual inspection of 10 cases, we were unable to verify the computations underlying the gold labels". This is an independent confirmation of our unreproducible-golds finding.
   - Evaluated on InsightBench (100 instances) and a new 20-article ACLED set. Relevant to Harshit's suggestion: what carries between layers is the insight bank and thesis. I did not see derived tables or workspace artifacts being passed.

4. **InsightEval** (Zhu et al., Findings of ACL 2026, pp. 34632-34656). Opened: https://arxiv.org/html/2511.22884v1, https://huggingface.co/datasets/zhenghaozhu/InsightEval, https://aclanthology.org/2026.findings-acl.1729/
   - 100 instances, each with a CSV and 10 insights plus 1 summary (about 1,000 insights). Six insight types. Built on InsightBench. Hugging Face lists 12.7 MB, CC-BY-4.0.
   - It documents InsightBench flaws: "format inconsistencies, poorly conceived objectives, and redundant insights", and "questions mention features or column names that are not in the source tables". This matches Patrick's findings.
   - Gold was produced by o3-mini writing and running Python, then "we manually verified the answers and insights". The CSVs are shipped, so spot-checking is possible.
   - Insights do not ship with code. The paper notes "Ground-truth annotations are necessarily incomplete."
   - Metrics are Insight F1, novelty, and G-Eval averaged over GPT-3.5-Turbo and Gemini 2.5 Pro. Its baselines were Pandas Agent and Agent Poirot.
   - Checkability: partial. No code means checking means re-deriving each number. It is still LLM-judged and the gold is LLM-generated. It does not fix our core issue.
   - I did not inspect the actual data.

5. **BLADE** (Gu et al., EMNLP Findings 2024). Opened: https://arxiv.org/abs/2408.09667
   - 12 datasets and research questions from the literature. Ground truth comes from independent expert analyses. Matching is value-based and LM-based on analysis decisions (variables, transforms, models).
   - Ties to us: a "valid alternative analyses" framing could handle the relationship-mismatch cases. Too small for a quick benchmark swap. I did not check how it is scored per task.

6. **InsightBench** (Sahu et al., ICLR 2025). Snippet only: https://arxiv.org/html/2407.06423v3
   - Version discrepancy: v1 says 31 datasets, v3 says 100. This may explain "numbers don't match paper" (UNVERIFIED).

7. **QRData** (Liu et al., ACL Findings 2024). Opened: https://arxiv.org/html/2402.17644
   - 411 questions (248 multiple choice, 163 numeric), 195 data sheets. Numeric answers within ±3%. ChatGPT is used only for answer extraction (98% accurate on a 50-item check).
   - No-data result: "two out of three models perform better without data access." The 290 text-only QRText questions scored 59.7% vs 57.9% with data. Best GPT-4 accuracy is 58%.
   - Ties to us: the same no-data problem exists here too, and DSGym filters it. Use QRData-Verified, or filter on our own no-data run.

8. **DSBench** (Jing et al., ICLR 2025). Snippet: https://arxiv.org/abs/2409.07703
   - 466 analysis tasks (ModelOff) plus 74 modeling tasks (Kaggle). Best agent 34.12% on analysis.
   - **DA-Code** (500 tasks, best about 30.5%, snippet): https://arxiv.org/pdf/2410.07331
   - **ScienceAgentBench** (102 tasks from 44 papers, output is a Python program, best 32.4%, snippet): https://arxiv.org/abs/2410.05080
   - These are not hypothesis-style benchmarks. Their scoring is program execution or exact match. Weak fit for our claims.

9. **AutoDiscovery / AutoDS** (Ai2, NeurIPS 2025). Snippet: https://arxiv.org/abs/2507.00310
   - Open-ended discovery with MCTS over hypotheses, guided by Bayesian surprise, on 21 datasets. It searches over hypotheses, which is relevant to "exploration never generates the right hypothesis".
   - No gold, so it is not a comparable benchmark.

10. **Hypothesis generation from data**
    - A 2026 paper on benchmarking hypothesis generation by AI scientists (snippet): https://arxiv.org/pdf/2610.05197. It reports "a substantial gap between the hypotheses generated and the underlying mechanisms". The PDF was unreadable, so the name "MechHypoBench" is from the search summary only.
    - A paper on AI-scientist evaluation pitfalls, including leakage (snippet): https://arxiv.org/html/2509.08713. Cite as general support only.

11. **Judge reliability**
    - Judge Reliability Harness (RAND), snippet: https://www.rand.org/content/dam/rand/pubs/research_reports/RRA4600/RRA4618-1/RAND_RRA4618-1.pdf. It argues judge config and rubric are "rarely evaluated".
    - A DataRobot blog post (snippet): https://www.datarobot.com/blog/llm-judges/. It reports a judge fooled by plausible-sounding answers, skewing results 10-20%. Low authority (Tier 5).
    - I found no paper on judges rewarding vague-but-agreeing answers in hypothesis benchmarks. Your 0.5-vs-0 evidence would be original.

12. **AstaBench** (snippet): https://arxiv.org/pdf/2510.21652. It reportedly includes DiscoveryBench with a best score of 33.7 (via a 2026 citing paper). Not opened.

**Gaps**
- UNVERIFIED: Kosmos, The AI Scientist (Sakana), HypoGeniC, and DiscoveryWorld. I recall them from memory and did not search or open them.
- DSGym's per-suite post-filter task counts were not retrievable.
- I did not run InsightEval or QRData, so I have no cost or SHELDON-compatibility evidence for either.
- I did not verify that DSGym's no-data result on DiscoveryBench used the same split as ours.