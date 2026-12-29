# Study69 | Weighted verification on unused Crossref records

This test isolates a step in a literature import after the destination and the remembered rule are verified. It does not sample model responses or call a production PaperMind service. Study67 and Study68 cover the upgrade, source fallback and target checks. The two views and interval uncertainty here follow Study65. The record identifiers, years and encoded page lengths are real. Page layout, price model, caps, destinations and grants are controlled.

## Recompute without a network connection

Run from the repository root with CPython 3.10 or later, assertions enabled. No extra packages or keys are needed.

    python -B Study69/weighted.py
    python -B Study69/audit69.py

The first command checks 2,000 small synthetic instances against exhaustive enumeration. The second verifies lock.json, earlier DOI exclusions, the cost of all 2,112 plans, every sparse dual witness, all inclusion vectors and 1,159 receipt hashes. It writes summary.csv, paired.csv, primary.csv and topics.csv to output/69. The recorded run used CPython 3.10.11 and SQLite 3.40.1 on Windows. Timing samples are in nanoseconds. Summary columns report the median of per-task medians in microseconds and the sum of per-task medians in milliseconds. The primary statistic uses the sums.

## Repeat locally in a fresh directory

    python -B Study69/bench69.py replay69
    python -B Study69/verify_db.py replay69
    python -B Study69/audit69.py replay69

This creates two isolated SQLite files, an internal file lock, measured raw.json and tables under replay69. Use a new directory for each rerun. Timings depend on hardware and scheduling. Keep generated databases outside published artifacts. verify_db.py opens both databases read-only and checks their contents directly. The released raw.json contains receipt digests and all inputs for regenerating the databases.

## Data and sampling

cohort.json supplies DOI and issued year in response order for every included batch. These fields were extracted from the archived [Crossref Works endpoint](https://api.crossref.org/works). No paper files are required. For a refreshed sample use the first 30 title queries and parameters in [collect.py](../Study64/collect.py). Save each response as its zero-based query index with a .json extension (0.json to 29.json). Request 1,000 results with DOI and issued fields and publication dates from 2020-01-01 through 2025-12-31. Given those responses in a folder named snapshots and an empty existing output folder named extracted, run

    python -B Study69/sample.py snapshots extracted

sources.json lists original response hashes and retained pool sizes. Live rankings and metadata can change. Use the supplied cohort for exact replication. The extractor removes previous Study59 source hashes, Study61 and Study64 DOIs, duplicate identifiers and incomplete tails. Study67 and Study68 used subsets of Study64. Topics and the original query responses recur, so disjoint identifiers do not imply an independent deployment.

## Interpretation

Read [the frozen protocol](protocol.md) before comparing timings. One primary test uses 30 paired search topics and excludes all writes. The capped replay separately records complete selected lists only if the plan fits. Supplementary Section 58 distinguishes uncapped verification and capped receipts. The secondary hybrid uses Leaf reductions followed by the same exact sparse algorithm. It reaches the same byte minimum. No statistical improvement in agent completion or user latency is inferred from planner timing.
