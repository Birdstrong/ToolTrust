# Study68 | Reuse a verified rule and retrieve it only when missing

This follow-up uses all 60 Study67 requests in 15 search topics. It reuses model outputs and the first-session database. The 29 conditions give 1,740 repeated outcomes. Do not count them as independent users, fresh samples or a second model run. The design is exploratory. The input hashes were recorded before the new service runs. They are an internal consistency check.

## Offline audit with Python 3.10 or later

From the repository root, with assertions enabled, run

    python -B Study68/audit68.py
    python -B Study68/clusters68.py

The first script verifies inputs and recomputes history failures, expected DOI sets, reports, grants, page coverage and outcomes. The second draws 20,000 bootstrap samples of 15 intact topics (seed 68025). See output/68. The paired.csv file uses individual tasks. topics.csv uses the sign of each nonzero topic total and includes tied topics in bootstrap resampling. The paper uses topic-level sensitivity only. A zero empirical interval for identical outcomes does not imply equivalence in the population.

- formation.csv decomposes all initial attempts, including mistaken destinations and empty category omissions.
- outcomes.csv counts committed reports by gate, source condition and planner. Queries count successful source requests. Availability is a known signal. Pages count actual date reads. Counts exclude directory, grant and revision checks, model tokens and materializing rows. The blocked column is a subset of held. Unsupported is separate from a known error.
- labels.csv is a resolver check on scripted ASCII aliases. It is separate from database execution. The first policy takes the first top match after explicit normalization. Deterministic uses lowercase plus punctuation replacement. All conditions use exact normalized equality at score 100.
- runlock.json lists the selected files locked before execution. Carry files byte-for-byte, including line endings. trials.json has per-task normalized outputs. SQLite clones and environment-specific logs are excluded.

## Live service replay

Follow Study67/README.md and use its archived responses to reconstruct the initial old.db. Keep it outside this repository. Use the same environment and pandas worker configuration. Make an empty absolute RUN68 folder and supply the absolute path to RUN67/old.db. Run the first command with the PaperMind environment activated. No existing database will be overwritten.

    python -B Study68/run68.py RUN68 RUN67/old.db
    python -B Study68/dbcheck68.py RUN68

The adapter creates a local rule store with the same reference values as Study67. It tests paired online, offline, contradictory revision attestations and revocation schedules. All hybrids share the same fallback. Direct always looks up a rule after a valid project decision when online. Memory-only skips lookup. Field checks disputed search pages. Leaf and fast use two page orders, the same 4-page limit and the original Leaf or exact planner. Readiness requires the complete selection. Only the diagnostic agreement-only arm disables independent target verification. These are disposable copies with two writable projects. It must never be used for production. Study67 uses the actual PaperMind collection, item and memory services with an experiment adapter for grants, approvals and reports.

## Resolver dependency check

Use a separate Python 3.10 interpreter. Install the two releases into independent subdirectories using absolute paths.

    python -m pip install --only-binary=:all: --target RUN68/rf2 RapidFuzz==2.13.7
    python -m pip install --only-binary=:all: --target RUN68/rf3 RapidFuzz==3.0.0
    python -B Study68/labels68.py RUN68

The [RapidFuzz release notes](https://github.com/rapidfuzz/RapidFuzz/blob/main/CHANGELOG.rst#300---2023-04-16) document the default processor change. The test uses two real releases with constructed labels. No user is asked to choose a target. To rescore a live run copy only trials.json, labels.json and runlock.json from RUN68 into Study68 in a disposable clone and run both offline scripts. The raw DOI records and model dependencies are documented in Study64 and Study67.
