# Study64 | Evidence selection through a committed import

## Score the frozen runs

Use Python 3.10+ from the repository root, with assertions enabled. No database writes or model downloads are required for this check.

    python -B Study64/audit64.py

This verifies the local manifests, recovers prices from measurements, solves each weighted case twice with different exact algorithms, runs all heuristics, reconstructs both policies and checks the digests of the project and article sets in 3,330 database readbacks. The records describe 360 new tasks in two arms plus 261 reused tasks in five conditions and two arms. Each dataset shares proposals or instructions across arms. The 261 swapped calls are new model inferences on old tasks. No simulated actor represents a recruited user.

* output/64/imports.csv gives one line per arm and condition. Late is the original Study63 result. Early is the same primary proposal after moving the confirmation. The known and fresh rows start with an explicitly selected project, an old default flag and no model choice. A wrong-target import counts as an error even if authorized. A deferral in the revoked condition includes denied commits.
* paired.csv uses paired batch sign tests and resamples 20,000 times at the cluster level. by_query is the sensitivity check on the same 360 primary trials. fresh.csv gives the two prices and outcome difference for every trial. Counts across cutoffs are not distinct articles or users.
* position.csv uses first and swap_first for the displayed first position in each order. stable counts the same semantic destination among proposals naming both. noisy flips a scripted answer with probability 0.1 per ID, including both false acceptances and false refusals. There are no production writes.
* costs.csv gives full additive costs, feasibility, coverage among feasible decisions, and planning time. weights.csv contains case-specific caps. The archived latency proxy is the median of 11 warm SQLite lookups for each page in ticks.json. Byte lengths are compact uncompressed UTF-8 JSON body sizes for four identifier/year pairs. This is a local serialization protocol. No provider tariff or live network latency is assumed. Measurement costs were common to both selectors and excluded from the optimization. Cost64 timing includes building the graph in the independent solver, while the original policies start with page masks.

## Fresh application run, target Windows

Use the exact [Study63 environment and service instructions](../Study63/README.md). Configure PAPERMIND_BACKEND, TT_LLAMA_SERVER and TT_MODEL_DIR. Use an unused private location and disposable SQLite copies. Replace PRIVATE below with an absolute local directory. The fresh command creates its own 360 session histories. The dev and swap steps start with copies of the unmodified 261-task history.db produced by Study63/history63.py. They must refer to the same historical projects. Run these steps in PowerShell using the application environment.

    New-Item -ItemType Directory -Path PRIVATE,PRIVATE/swap,PRIVATE/dev
    python -B Study63/history63.py PRIVATE/initial
    Copy-Item PRIVATE/initial/history.db PRIVATE/swap/history.db
    Copy-Item PRIVATE/initial/history.db PRIVATE/dev/history.db
    python -B Study64/swap64.py PRIVATE/swap
    python -B Study64/run64.py PRIVATE/fresh fresh
    python -B Study64/read64.py PRIVATE/fresh fresh
    python -B Study64/run64.py PRIVATE/dev dev
    python -B Study64/read64.py PRIVATE/dev dev
    python -B Study64/cost64.py PRIVATE

To replay the published swapped proposals instead of invoking models, copy Study64/swap.json to PRIVATE/swap/proposals.json and skip swap64.py. Keep DB files and model transcripts private. New timing samples and generated calls need not match. Compare fresh/records.json, dev/records.json and swap/proposals.json with fresh.json, dev.json and swap.json respectively. The service checks ownership and seed records through the native schema and verifies item sets on an independent read-only connection. Observed timing values come from the recorded target. Do not overwrite the archived manifests.

## Source

The released new.json contains only public DOI and issued-year pairs and grouping metadata. The frozen collection script queries https://api.crossref.org/works with a fixed query order. It skips previously used Study61 DOI and Study59 case hashes. Keeping the first four complete batches per title query resulted in 30 queries. To acquire a separate sample run the following command with unused paths.

    python -B Study64/collect.py PRIVATE/queries PRIVATE/new.json

Live search ranks change. Use the archived dataset for exact reproduction. The files in freeze.sha256 identify inputs and execution code before the import comparison, observed.sha256 identifies exports and cost code after execution. Local hashes do not provide independent preregistration. The original study data and controls remain intact.
