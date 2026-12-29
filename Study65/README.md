# Study65 | What the exact cover adds

This is a post hoc analysis of Study64. We compare a faster implementation with tougher controls, without changing the original tasks or replacing the locked comparison. Historical results remain in Study61, Study63 and Study64. The 3,429 new policy executions reuse 621 decisions. These are not independent user observations.

## Offline replication

From the repository root use Python 3.10+ and the project dependencies. No network or service credentials are needed for replay.

    python -B Study60/audit60.py
    python -B Study61/audit61.py
    python -B Study63/audit63.py
    python -B Study64/audit64.py
    python -B Study65/audit65.py
    python -B Study65/figures65.py

The final audit checks the observation files, 512 small graph instances, all plans and their costs, simulated cutoffs and destination interventions, plus archived receipt and item digests. It never overwrites observations. The seven CSVs in output/65 report the control outcomes, case-level costs, selector medians, structure, query counts, budget curves and paired intervals. The plots also use the original two-article and order-switch data. The bundled records contain derived outcomes and timings. The control decisions were measured on the same original batches as the reference. Only the original 16-page cap has database outcomes. At other budgets we rethreshold complete plans. The sum of the feasible-count gaps equals the difference in full costs.

## Regenerate measurements privately

For timing only, create an unused directory, then run python -B Study65/benchmark65.py PRIVATE. Compare its timings.json with this directory. Use one warm-up plus seven randomly interleaved rounds per problem. The summary statistic is the median of within-problem medians. Recorded durations are machine-specific. Timings exclude page mask construction, access, app calls and writes. The weighted fast path invokes the unchanged general cut. No cost vector contains current year values. Size predictions use known identifiers and constant-width years. The time proxy was profiled offline on the same catalog.

For writes use [Study64 environment and histories](../Study64/README.md), including its application configuration. Copy only the untouched dev and fresh history.db files to corresponding empty subdirectories of a new PRIVATE location. Use disposable databases only. The no-veto control deliberately allows selecting an unintended test project. It retains the grant and revision checks. No live inference is needed.

    python -B Study65/run65.py PRIVATE/fresh fresh
    python -B Study65/read65.py PRIVATE/fresh fresh
    python -B Study65/run65.py PRIVATE/dev dev
    python -B Study65/read65.py PRIVATE/dev dev

Each read65 run opens the databases in read-only mode and exports records.json. Compare with fresh.json and dev.json respectively, ignoring timing fields. ASK responses remain unresolved. The first-card and uniform policies use the old provisional code. The script rebinds all eligible proposals before writing. The veto is a scripted test of intended destination. The release omits user databases and raw prompts. See design.md for limits.
