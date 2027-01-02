# ToolTrust · Study 86

This post hoc study uses fixed recorded proposals. It requires Python 3.10+ and the Python standard library. No new inference, network requests, deployments or user data are needed. The two input CSVs and six derived CSVs are provided here. Run the commands from the repository root.

```text
python -B Study86/verify86.py
python -B Study86/analysis86.py .
python -B Study86/verify86.py
```

Use a fresh working copy. The analysis overwrites only the study's out/*.csv. Running with -O disables assertions and is unsupported. The reporting script was checked on Python 3.13 and 3.10. The source data for detail.csv are output/71/detail.csv from Study71/audit71.py, and paired_proposals.csv comes from extensions/Figures85. To regenerate these inputs from the core records, follow the auditing steps in extensions/Figures85 and compare the files before running the study.

## What is measured

- decomposition.csv reports percentage points. Terms hold the initial or final error share fixed in turn. The clustered percentile intervals use 20,000 paired draws with seed 8601, keeping all observations from each sampled history or repository.
- position.csv compares the original model answers against the first item and the mean of a uniform rule. Columns refer to destination choice among fixed affordable plans. The task generator supplies the intended queue independently of the model.
- gate_trace.csv gives separate SQLite state checks on four counterfactual link conditions. Bytes is the complete plan price, including for held actions. The original CLI, current grant and historical data are held fixed conceptually. The new test applies the write effect using a local SQL update. Switch instructions are supplied directly. Expiry and recognized conflicts both remove the link. Silent flip selects the opposite queue in the two-option setting.
- gate_expected.csv interpolates expected counts under specified marginal fault probabilities. These are not observed population frequencies.
- withdrawal.csv gives the original lower bound, a feasible extension of the old plan, and three freshly computed plans for every window and withdrawal level. Removed counts use the floor per window. Truth is computed from the archived change counts. The script verifies the exact solver's primal and dual certificates and independently reconstructs the result under all plans.
- summary.csv counts full bytes once per window over 208 windows. matched_proposals is a projection over 624 requests. No additional live submissions took place. The supplement gives the bounds, assumptions and counterexamples.

The reference checks compare the judgments to the original designed task. The matched link under a correct reference is an assumption of the test. This study does not measure how accurately an agent derives intent from free text.
