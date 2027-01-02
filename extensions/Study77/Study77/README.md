# Study 77 | Evidence retained after an incomplete review

Internal controlled replay on the same 13 repositories as Study75. The application requests a complete list of qualifying changes in a rolling 16-commit scope. Each report has an assigned queue. Names, model proposals, the Git API version, production permissions and human behavior are not varied. Only rolling membership, a controlled threshold schedule and injected stale-commit tests change. Do not infer agent-level superiority from the offline diagnostics.

## Run the primary study
From the root of the extracted archive with history.json and Study77/. In the source tree use Study75/results/history.json in place of history.json. The input is the archived list of commits and textual Python churn counts with digested paths, in chronological order. The archive includes the original extraction helper and reference pins under provenance/ for traceability. No checked-out repository code runs. Use the supplied input to reproduce the exact sample. Keep the original line endings for hash verification.

    python -B Study77/run.py history.json fresh77
    python -m pip install numpy==2.5.4 networkx==3.7
    python -B Study77/audit.py history.json fresh77

Use Python 3.13 for this sequence, with assertions enabled and a new directory for each run. Primary planner also tested under Python 3.10.11. To recheck archived reports directly, replace fresh77 with results in the audit command. Byte counts include only application evidence replies. Manifest costs are serialized estimates reported separately. Local timings are not endpoints. Historical facts are immutable commit/path pairs whose scope is checked each round. All policies call the same exact weighted two-view solver, including in the pack baseline. When a full report fits, all use that plan. On a shortfall only the choice of evidence to retain differs. Suffix finds the largest recent block whose entire unresolved set fits under today's prices. This is monotone because dropping the oldest commit removes constraints while page membership and price stay fixed. It does not guarantee optimal future performance.

## Post hoc diagnostics
Run these after run.py and audit.py.

    python -B Study77/switches.py history.json fresh77
    python -B Study77/ceiling.py history.json fresh77
    python -B Study77/page_bound.py history.json fresh77

Switches are matched-state counterfactuals at steps 16, 32 and 48, not independent policies. Keep all past verdict inequalities, then add exact values first fetched on successful rounds or refetched on successful rounds, then include any other in-scope facts from incomplete attempts. Full recheck starts with no retained information. The changed_if_old_rule flag uses the same live rows under the prior cutoff. Only facts_possible is the observed full-memory condition.

For a report due at step t and any start s, facts released since s must be read between s and t. Their indices can only decrease as older commits expire. The row bound charges each required record once. The page bound relaxes the per-step limits to a pooled budget in the interval, while excluding pages individually above the cap. A commit page costs at least its final price. For a path, the last purchase can cover a prefix of the live rows in release order. Its cost is at least the cheapest affordable price between release of the last covered obligation and t. These lower bounds increase monotonically with release. Give a path one right node per obligation, charge successive price differences and force predecessor selection. Connect the commit on the left to that obligation by an infinite-capacity arc. Any actual schedule induces a cover of cost at most its spend. Exceeding the interval budget proves infeasibility even with foresight. In page_bound.csv the label is the FIRST certificate found, so the row count there differs from testing the row bound alone.

Optional offline witnesses use OR-Tools 9.15.6755. Check the bundled schedules without a solver using the last command against results. To regenerate use a separate fresh77 directory and install ortools==9.15.6755 in a separate environment. Multithreading and a 40-second limit per episode can change the lower bound. The independent page upper bound does not depend on that solver.

    python -B Study77/hindsight.py history.json fresh77
    python -B Study77/check_offline.py history.json fresh77

Offline plans use future memberships. A report counts as possible when all required facts have been read. No human, model or new database write is claimed for these schedules. The archived offline lower bound is 3709. The upper bound is 3710. Sphinx episode 5 remains unresolved by one report. A prior HiGHS attempt timed out there. No post hoc result qualifies for the manuscript.

