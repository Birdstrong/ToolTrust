# Study 59 • evidence before commitment

This is a controlled extension of Study56. It has its own histories. The target used the existing PaperMind backend (branch changeversion/python310, revision f7c19e6a6ac0e2e9732a5998c6b3b2f8f07dacff) through the pinned [adapter](../app/adapter.py). The policy wrapper supplies the metadata, imports, version predicates and grants. Real local PaperMind services create rules, library items and audit records. The database is SQLite. The grant table, independent revision source and outages are lab fixtures. This does not measure live user behavior, network service latency or human integration time.

## Offline replay (Python 3.10+, standard library only)

From the repository root, without Python optimization, run

```bash
python -B Study59/audit.py
python -B Study59/diagnose.py
```

Both commands reapply the policies. The first checks the two internal manifests and 62,208 outcome records, writes tables under output/59, then audits the earlier 240- and 96-history cohorts and the common placement inventory. The second checks matched terminal receipts, the request lower bound and inference usage. It also covers the article-order reversal in the replay. No server starts. Each entry in fixed.json and models.json is an array of history index, model, format, article swap, event, policy, normalized answer, receipt or null, decision reason, query trace, rule lookup count, policy nanoseconds and service microseconds. A receipt gives the selected project, two flags and inserted positions. Field indices 0 and 1 are years, 2 is the encoding. Query separators are vertical bars. A receipt with no added items counts only when the requested selection is empty.

Start with fixed.csv (all host policies), pairs.csv (paired totals with 95% history bootstrap intervals and sign tests), events.csv and strata.csv (crossing mask in article order). primary.csv and primary_by_model.csv cover just the original order and unchanged environment. all_arms.csv includes all repeated scenarios. models.csv, usage.csv and failures.csv separate ASK, malformed output, project selection, budget and gate outcomes. order_control.csv is retrospective. The extra calls for a lazy order check are inferred from archived responses, not timed as a separate deployment. Git portability is in git.csv.

## Acquisition and scope

Run `python Study59/acquire.py PRIVATE` to retrieve the four Crossref API queries. The source fields are DOI, issued and title for 2020–2025. The frozen responses had 350 works each. A fresh search may differ. The pool had 1,387 entries after exclusions and deduplication. sample.py reads the response directory and seven internal inventories in this order: Confirm/block, Confirm/crossref, Confirm/fresh, Revision54/Trial/tasks, Revision56/Study56/tasks, private/app/Records/crossref and private/app/SupplementRuns/crossref (JSON). It excludes the union of 2,926 identifiers, orders the remaining papers by salted hash, takes the first 288 and draws scripted project and rule assignments with seed 59271. cases.json preserves issued years and one-way DOI fingerprints. Reuse these frozen fixtures. The private inventories and mutable original API responses are not needed for replay. Project topics and prompts are scripted independently of article content. Year eligibility is the only article selection criterion. The new triple sample excludes the listed prior inventories, not every publication ever processed by the authors.

## Fresh execution

Use a separate clean copy, the [service environment](../docs/SERVICES.md) and [model files](../docs/DATA.md). Set PAPERMIND_BACKEND, TT_MODEL_DIR and TT_LLAMA_SERVER. The hashes for all three GGUF files and llama-server.exe are in Study56/runtime.json. Set aside the original exported evidence before comparing new data. Run from the repository root with new private directories.

```bash
python -B Study59/models59.py ../private-inference
python -B Study59/service59.py ../private-service history
python -B Study59/service59.py ../private-service fixed
python -B Study59/service59.py ../private-service models ../private-inference
python -B Study59/git_transfer.py ../git-run.json
```

The first command binds llama.cpp to loopback and logs raw model text privately. The service commands require the PaperMind environment. They save and reload a seed library and rules, store each attempted import in an isolated account namespace, and check items and receipts using a separate read-only connection. Keep only classes.json, usage.json, fixed.json and models.json in a scratch copy of Study59 for rescoring a fresh run. The manifests cover the design and scoring code, not future generations. Never publish raw transcripts or databases. git_transfer.py creates a temporary bare Git repository with application grant and schema refs. It tests explicit transaction support, then uses the available atomic batch interface. Compare its 60 rows per executable with git_local.json and git_target.json. Different Git versions ran on different machines.

## Interpretation

The engineering control versions each field, uses bounds, selects a request by the number of differently labelled world pairs separated (bundle first on ties), and commits conditionally. ToolTrust checks feasibility before querying and drops irrelevant fields. With independent years, a minimal interval implementation can derive the same certificate. Do not infer lower total latency from smaller responses. The query oracle is local. Timings include policy, scheduled event if any, and submit/commit when attempted, excluding initial setup, model prediction and independent readback. The model is called once per variant and shared by policies. Swapping the papers permutes the two proposal flags, without fresh model generation. Swapping projects and counterfactual goals uses fresh model calls. No active API key or third-party article text is needed.

The design and policy manifests are internal records. The prompt and sampling design preceded inference, then the host and scoring implementation preceded service runs. This is not an external preregistration. Git trials and model order vetoes are diagnostics. No independent human integrator or labor diary was involved.
