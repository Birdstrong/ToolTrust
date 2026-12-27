# Paper-to-code index

`python reproduce.py --rerun-joint` runs the numerical checks in scratch directories. Use a scratch checkout when running individual lower-level programs since several regenerate outputs. The current draft has seven figures and eleven tables. Table numbers may change during typesetting.

| Paper location | Evidence and code | Interpretation |
|---|---|---|
| Fig. 1, Tables 1–2 | Concept illustration, terminology and sampling units | No statistical input for the blue/green illustration. Cohorts overlap. |
| Fig. 2 | `Replay/method51.py`, `Replay/placement.json` | Worked example using Brotli pair 14. AB is illustrative. |
| Fig. 3, Table 3, RQ1 | `Replay/retail_pairs.csv`, `binder.py`, `check_design.py`, `retail_plot.py` | 38 customers × 2 models × 2 operations. Recorded outcomes. Rebinding and lookup with binding both reached 138. |
| RQ1 defaults | `chain.py`, `chain.csv`, `years.json`, `reports.json`, `verify52.py` | 50 libraries × 6 conditions × 6 policies. The 50 gains depend on a verifiable revision with an unavailable rule source. |
| Fig. 4, Table 3, RQ2a | `Replay/mechanisms.py`, `compatibility_plot.py`, `Supplement/transfer` | 86 plans × 3 shared snapshots. Cluster by plan. Correct HOLD is a resolved verdict, not a write. |
| Cross-repository transfer | `Supplement/confirmation/compare.py`, `run.cjs`, `rebuild.py` | 1,073 flat plans, 6,104 overlapping scenarios. Matched overlay preserves 13 of 53 differences. |
| Fig. 5a–c, Tables 4–5 | `Replay/run_placement.py`, `inventory.json`, `components.py`, `plot_arms.csv` | Recompute eight component combinations and revoked controls. Model proposals for panel c are archived outcomes. |
| Fig. 5d–f, Table 3 | `joint.py`, `joint.csv`, `plot52.py`, `verify52.py` | 22,680 policy traces. Separately count requests, fields and calls. Bundled interfaces are controlled. |
| Table 6, paired imports | `Replay/papermind.py`, `paired.json`, `Records/verify.py` and normalized events | 48 active proposals on 24 pairs. 28 year checks per fixed/targeted arm. 38 exact imports include four correct empty sets. |
| Fig. 6, Table 7 | `Replay/reconstruct.py`, `replay.py`, `trace_checks.py`, `figure.py` | 1,200 records. 300 inactive, 142 eligible of 900 active. Two-read primary budget. Other budgets are sensitivity analyses. |
| Early project study | `Trial/events.json`, `outcomes.csv`, `guard.py` | 96 scripted histories. The original model repeated 2BA. Study56 is a separate sample without an example answer. |
| Fig. 7, Tables 8–9 | `Study56/decision.py`, `check.py`, `plot56.py`, `analyse57.py` | One primary proposal per history and model. Other prompts diagnose sensitivity. Direct initiation is deduplicated. |
| Table 10, RQ3 | `Replay/schedules.json`, `mechanisms.py`, `commit.csv`, `kubernetes/` | 8 scopes × 6 event types × 2 windows per policy. The schedule is controlled. |
| Table 11 | `Replay/run_placement.py`, `Supplement/library`, `Trial/guard.py`, `Replay/schedules.json` | Different denominators per failure mode. See `Supplement/transfer_control` for the grouped time-zone hour vectors and Git archive controls, and `Replay/coverage.py` for the missing second size. |
| Supplement | `Supplement/check.py` and `revision.py` | Transfer, two-target library, proposal replay, online decisions, linkage, sensitivity and transaction controls. The library shared-source arm produced 59 incorrect actions. |

The main output directory contains `metrics.csv`, `budget.csv`, compatibility transcripts and vector figures. `output/figures/placement2.pdf` is the six-panel placement chart. The three-panel predecessor in `output/placement2.pdf` is diagnostic. Separate optional service paths are documented in [SERVICES.md](SERVICES.md).

## Boundaries

The included studies reproduce the decision policies or recompute comparisons from recorded outcomes. They do not reproduce the original clock times, natural user behavior, every exploratory prompt, endpoint availability, or original third-party snapshots. In the online supplement, the ledger is exported as typed JSON and restored in memory. Prompt instructions and settings use equality hashes. Raw free-text responses are excluded. No private service logs, original research libraries, or user accounts are published. The repository contains neither a manuscript submission nor a formal archive DOI.
