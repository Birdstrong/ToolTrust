# ToolTrust | Decision replay

Run from this directory using Python 3.10+ with assertions enabled.

    python -m pip install -r requirements.txt
    python verify.py

For an exact package list see requirements-tested.txt (Windows, CPython 3.13).
Outputs are written to output/. No network or running services are used by verify.py.
Single-pass timing is machine specific and is excluded.

- tasks.json contains 1200 derived cases [candidate rows, reference row, year cutoff, binary reference decision or null]. Each row holds year, type, topic match, non-review, non-duplicate and unread. The last two fields and uncertainty are simulated. Reference fields supply answers only when read. An empty inventory indicates an inactive instruction. Full verification is uncapped. The grouped and explicit implementations of uniform EC2 are the same comparator.
- Expected key counts among 900 active cases are 766 first disputed, 853 greedy, 854 planning. These include correct skips. Positive selections are 33, 96, 97. The 300 inactive requests are reported separately.
- paired.json contains 48 [cutoff, codes, candidate years, response class, reference years] entries. Codes are in include/skip order. ASK and INVALID replace free text. papermind.py checks seven policies against application.csv. Expected exact final sets are 18 proposal, 29 fixed, 38 targeted, 39 full. Exact empty sets are included.
- Figure 6 and output/budget.csv use the locked cases. Only the two-read budget was prespecified. The supplementary budget2 plot uses archived HTTP aggregates and the locked replay. This subdirectory does not launch PaperMind, reproduce fresh LLM calls or redistribute service code.
- Method reference: Golovin, Krause and Ray, Near-Optimal Bayesian Active Learning with Noisy Observations, NeurIPS 2010. The implementations here are project code.

See the root README for the current release scope and data sources.

## Additional studies
Run python other_studies.py to recompute counts from retail.csv (policy and outcome), compatibility.csv (plan, snapshot, reference and verdicts, blank means defer) and commit.csv (scheduled Kubernetes checks). These are derived labels, without identities, prompts or access details. Counts describe archived executions. They do not recreate the live services. Expected exact retail totals are 64, 102, 138, 138. Compatibility totals are 126, 178, 254. Invalid writes are 64, 32, 8, 8. The two conditional policies miss 8 and 0 legitimate writes respectively.

## Mechanism reconstruction

- Run python mechanisms.py for compatibility and Kubernetes. plans.json gives the three raw vectors and per-plan constraints in sorted local field order. Null means absent. dependencies.csv maps local names to anonymous shared dependency IDs. The checker recomputes each requirement, chooses the first disputed field if needed, then compares survivor IDs against archived survivors.json and per-case verdicts against compatibility.csv. It outputs constraints.csv and transcripts.csv. A blank field means no read. A missing version on a read is distinct from no read. An empty verdict means defer, 0 means HOLD and 1 means PASS. HOLD does not install software. The version vectors are inputs, not a live installation.
- schedules.json preserves one isolated execution per arm and schedule. Pair on scope, event and window, never on run number. Within-run id, rev and data scope values are equality tokens. Initial and last policy observations precede the attempt. Early changes precede the recheck, late changes follow it. pre is the destination observed before the patch. The separate grant is observed at final readback under the single-change schedule. This is not an atomic snapshot across objects. HTTP 0 indicates no attempt. Tests are reconstructed from the last observations and checked against the recorded predicates. paired_commits.csv records 96 schedules per arm. No credentials or service access required.
- Run python reconstruct.py for matched placement, candidate generation and the additional paired sensitivity check. placement.json preserves measured sizes, possible compressed lengths and observations. Table 4 uses one read on the same 98 cases, including the raw-size arm. The two-read targeted arm with early stopping takes 110 reads, distinct from 360 unconditional observations. features.json contains year, type and two title features in sampled order. The generator reconstructs the 1200 derived inventories from these inputs. The policy does not discover withdrawals. Calls on inactive records see an empty inventory. Source collection, title processing and DOI disjointness checks are outside this derived package.
- The paired import sign-flip enumeration is a retrospective sensitivity analysis using 24 article pairs with two proposals per pair. It is separate from the locked DOI comparison. The six-field HTTP rows in application.csv and retail outcome counts are archived summaries. This package does not reproduce native services, model calls or original collection.
- Figure 6b shows unresolved ineligible papers, equal to 758 minus the exclusions in output/budget.csv because these arms returned no incorrect decisions. Only the two-read cap was locked. The figure script exports vector PDF and SVG plus PNG.


## Audit trail and denominators

* retail_pairs.csv links four policies by customer, model, operation and a proposal token. The export checks equality of archived proposal hashes before issuing tokens. Tokens do not disclose prompts. check_design.py checks all four arms per proposal, transitions and net changes across customers.
* plot_arms.csv supplies the fixed and targeted placement results for Figure 5a,c. Panel b is recomputed from placement.json. Run placement_plot.py to render PDF, SVG and PNG. The two-read targeted arm in reconstruct.py stops early. Full verification in Figure 5b always reads both files.
* check_design.py includes a mixed-revision logic regression. It is a counterexample, not a new service trial. It reproduces paired intervals in percentage points (20,000 replicates; seeds 2101, 521 and 3404), and the retrospective article-order check. Run mechanisms.py first. verify.py runs them in order.
* protocol.md and lock.json are unchanged copies of the internal protocol and nine original file hashes. They cannot independently establish the freeze time. The public replay is a derived implementation. See PROVENANCE.md for the mapping. sampling.json uses ranks in the sorted union of the valid search records and previous DOI pools. Remove prior ranks, shuffle in ascending input order with Python Random(82014), take 1200 and check row alignment with features.json. Hashes of derived feature rows were generated during export, not during the original freeze. The package does not independently authenticate Crossref titles, original dates or external identities.

Run python components.py for the eight component combinations in Table 5. The 2,880 rows cover 180 cases under eight policies and two authorization states. This offline package excludes the private application, user logs and article PDFs.

## Additional diagnostics
Use Python 3.13 with numpy 2.2.6, python-dateutil, six, pytz and tzdata. From this directory run
    python -m pip install --target ../pd2.2.3 --no-deps pandas==2.2.3
    python -m pip install --target ../pd3.0.0 --no-deps pandas==3.0.0
    python extension.py
    python access51.py
    python method51.py
    python figure.py
years.json contains only the saved cutoff and years per simulated test account. Timings vary by hardware. See https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html for the changed observed default.
