# Verification over two page orders

Run from the repository root with Python 3.10+ and assertions enabled. Neither credentials nor API calls are needed for the frozen replay.

    python -B Study60/audit60.py
    python -B Study61/audit61.py
    python -B Study61/figures61.py

The last command uses the repository plotting dependencies. Tables go to output/61 and editable vector figures to output/figures. The top-level reproduce.py runs these steps. See design.md and confirm_design.md for the two internal locks. We inspected the 24-record results before designing the 96-record follow-up. Frozen hashes protect the specified inputs and programs. They do not certify independent preregistration.

## Reading the results

* totals.csv reports an exact whole set under a cap, counts nonempty sets separately, and distinguishes planned pages at full resolution from pages used with the cap. A policy whose plan exceeds the cap defers before reading. Recorded planning times are single-run elapsed medians in microseconds, excluding service time.
* trace24 and trace96 identify matched batches. The three cutoffs share the same batch. In paired24 and paired96, i resamples whole batches and topic resamples complete searches. Positive differences favor cover. An exact optimum can only tie or improve on feasible covers. Interpret magnitude and frequency in this workload, not sign tests as evidence of universal superiority.
* Each disputed article must be read. Its two page addresses are endpoints of an edge. A minimum page cover solves this access problem with a standard minimum cut. The audit checks small optima by enumeration and large unit-cost optima by disjoint edges. All page boundaries, year intervals, cutoffs and flag changes are controlled. Crossref supplies DOI and issued year. It does not provide this access contract.
* reuse.csv compares seven cache policies on Study59 histories. Version/whole and scoped/full have identical invalidation in this fixture. Fields and rule lookups are separate. risk.csv and feedback.csv reanalyse Study60 submissions and model response assumptions analytically. These are not measurements of human feedback.

## Optional local-service rerun

Use the PaperMind backend and pinned adapter described in [Study59](../Study59/README.md). Set PAPERMIND_BACKEND to the backend directory and run with that environment's Python. The following sequence requires a fresh private output directory. It uses scripted grants and isolated local SQLite files. It never writes to a production library.

    python -B Study61/service.py history ../private61
    python -B Study61/service.py page ../private61
    python -B Study61/service.py reuse ../private61
    python -B Study61/large.py ../private61/scale.db
    python -B Study61/check_service.py ../private61

The small cohort uses PaperMind item services and the local transaction adapter. The larger cohort records verified decisions only. The checker compares receipts and database state and ignores timing differences between machines. Keep databases outside the repository. page.json, reuse.json and scale.json contain the archived trials.

## Optional new data

Use acquire61.py and acquire_large.py with separate output directories for two sets of public Crossref /works searches. For a fresh sample, supply the Study59 raw works directory and its seven exclusion files in the order documented in Study59. Each command below uses LIST1 through LIST7 as file paths to substitute. Historical private exclusion files are unnecessary to reproduce the published scores. The changing source rankings prevent exact recollection from the live API.

    python Study61/acquire61.py ../queries61
    python Study61/sample61.py ../queries61 ../works59 ../new24.json LIST1 LIST2 LIST3 LIST4 LIST5 LIST6 LIST7
    python Study61/acquire_large.py ../second61
    python Study61/sample_large.py ../second61 ../works59 ../queries61 ../new96.json LIST1 LIST2 LIST3 LIST4 LIST5 LIST6 LIST7

Use batches.json and large.json for the frozen analysis. Keep new samples in a separate working copy and freeze them independently before scoring. No full text, user credentials, raw query responses or production logs are needed.
