# Study 77 | Recovering from a verification budget shortfall
Internal freeze, 2026-12-30. All workloads are replays of the Study75 Git archive. No new model or user and no production claim.

## Claim map
Primary claim under test: retaining verified facts from an incomplete attempt with expiry-aware selection improves the number of complete, authorized rolling reports relative to a strong partial-read cache. Reusing evidence must never imply reusing authority. Report incremental work vs waiting. Do not use significance as a stopping rule.

## Blocks and data
Use all 13 pinned repository traces in chronological order (384 first-parent commits each). Use all textual Python commit/path changes. Six disjoint 64-commit episodes per repository. At the start store the flags from an approved report at churn >=10 on the first 16 commits. At refresh include the latest 16 commits (49 successive requests including the initial scope). Policy thresholds 20,15,25,20 on steps 0-15,16-31,32-47,48. Newly appended changes have no old verdict. Withdrawn changes expire. Project is supplied and constant, grant valid. Carry exact counts only within a trace and authorized scope, keyed by immutable commit/path. No next-commit information. Manifest includes page membership, price, revision and prior flags. Same metadata for every arm. Compact JSON page of local record positions and eight-digit counts, grouped by commit or path. Price by actual payload bytes. Report metadata separately. No partial writes.

## Methods
All policies use the identical weighted minimum cover on live unresolved changes and its lower bound. If feasible, fetch it and conditionally replace the whole queue. If infeasible, wait (original), or use productive remaining budget. Compare maximum new facts per byte, remaining lifespan per byte, and packing affordable pages from the minimum cover by lifespan per byte then filling from all pages. Candidate C2 keeps the longest fully verifiable newest suffix under today's prices and fills spare bytes by lifespan per byte. A shortfall is never permission to write. Independent trial per arm and budget. No future knowledge. No success bonus for withholding. Mirror attempted primary writes under grant revocation and revision change separately.

## Main-text rule
512 bytes per refresh as in Study71. Compare safe correct reports / all refresh requests with each of the three partial controls and wait. Require >=1 percentage point absolute gain against the strongest aggregate control, paired 95% whole-repository bootstrap lower limit above zero against all four, no wrong or stale writes, no more payload bytes per success than the strongest aggregate control. Seed 77017, 20000 paired cluster draws. One locked run. Ties, per-repository results, overhead and losses retained. Do not tune thresholds or add cohorts after scoring. Only a pass permits a short RQ2 addition.
Secondary sensitivity 128, 256, 1024, 2048 bytes. Diagnostic ceiling: at most all requests, and a change whose two pages exceed the cap and is absent from memory cannot be freshly read. No universal guarantee for online selection.

## Execution
M0 synthetic checks of exact cover and selected suffix. M1 replay controls and candidate on CPU (minutes, no GPU or human evaluation). M2 independently reconstruct every report and receipt, check equal access and read caps, reject on mismatch. M3 score clustered comparisons and archive. Gate on stored outcomes, no model advantage claim. Stress and sensitivity belong in the artifact.
