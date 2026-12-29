# From a page plan to a verified import

## Frozen replay

Run from the repository root using Python 3.10 or later with assertions on.

    python -B Study60/audit60.py
    python -B Study61/audit61.py
    python -B Study63/audit63.py

The top-level reproduce.py also runs these checks. The earlier scripts supply the utility and page-cost ledgers. Study63 uses the DOI/year fixture in Study61/large.json. See Study61/README.md for sourcing from Crossref. The full analysis works offline. Files in output/63 are derived.

* integration.csv contains every arm and schedule. Model and policy IDs are in common63.py. Strong and replace deliberately run the identical selector independently. noGate retains the confirmation. Authorized deferrals include ASK (stop_invalid), source misses, over-cap plans and project vetoes. Defer in the revocation condition includes protected refusals. Invalid denotes a committed receipt despite revocation. Counts refer to receipts unless named n_items. Every selected record requires a separate catalog lookup at insert time.
* marginal.csv tracks the eight extra feasible decisions for the supplied target. An actual proposal can name the other project and change the cutoff. inference.csv preserves all three cutoffs per batch. paired.csv conditions timing on both arms writing exactly. models.csv is descriptive because the three assignments differ.
* budget.csv compares fixed plans at every cap including zero. cache.csv reconciles the earlier partial and later joint invalidation ledgers. utility.csv uses Study60 structured proposals, separate from these new calls. example.csv maps compressed figure labels to physical DOI pages. index.csv is a separate local revision-key test with no remote index service.
* observations.sha256 covers normalized exports after scoring. The design and run manifests cover specified files at two internal checkpoints. They do not certify chronology or third-party registration. The audit reruns each decision, checks saved evidence, receipts, sets via digests and aggregate retail counts. The independent database readback requires the private run or a fresh service run below.

## Fresh isolated application run

Follow [service setup](../docs/SERVICES.md) for the pinned PaperMind checkout and application dependencies, and [weights](../docs/DATA.md) for the local model files. Set PAPERMIND_BACKEND to the backend folder, TT_MODEL_DIR to the directory containing the filenames in Study56/inference.py and TT_LLAMA_SERVER to the pinned Windows llama-server executable. Use an unused private path. Ports 19763 through 19765 must be free. Run all commands from the repository root, with the application environment active.

    python -B Study63/history63.py ../private63
    python -B Study63/model63.py ../private63
    python -B Study63/run63.py ../private63
    python -B Study63/readback63.py ../private63
    python -B Study63/index63.py ../private63

For fixed-proposal service replay, copy Study63/proposals.json to ../private63 in place of the model command. The last three steps create 27 isolated SQLite copies and normalized ledgers. Keep transcripts, logs, archives and databases private. Compare new ledgers separately. Timings and new generations can differ. To audit a fresh run use a scratch clone, replace only the four JSON exports with the same names, and recompute observations.sha256 there for the new inputs. Never replace frozen evidence. The published marginal-case assertion is specific to the frozen proposals.

The adapter calls the local PaperMind backend directly, with publication year and a DOI-based title, and stores the collection relation. The grant, code, confirmation and two-order page interfaces are experimental. Revision predicates guard the receipt in the same transaction as the inserts. Timing totals add recorded proposal latency to host and commit time, excluding setup, simulated changes and human response time. The pager exposes intervals to planning and full dates only on selected pages. History setup and page indices are measured separately. No live account or network timing is implied.

## Optional retail check

Obtain the [EvolTool repository](https://github.com/evoltool-benchmark-project/EvolTool) separately. Use its tau_bench/envs/retail folder as the zip root. Include exactly data/{orders,users,products}.json, tasks_{dev,train,test}.py and tools/{cancel_pending_order,modify_pending_order_items}.py. The eight byte hashes in retail.json identify the tested snapshot. Execute only with the matching trusted archive. The script verifies hashes before loading the vendor invoke functions.

    python -B Study63/retail63.py ../retail.zip ../new-retail.json cecd1994af39bc684011faf5d9a9074b74296047151b523bd889d239033334e9

The output should match retail.json as parsed JSON. See retail.md for split, calibration, unavailable replacements and negative controls. The operation families were known. This is an extension on other synthetic customers, not an official leaderboard run. No vendor files or private account data accompany the release.
