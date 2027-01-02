# Study 81 | Reusing a certified total order
Run from the extracted archive root using Python 3.13 for the audit. Keep source bytes unchanged and Python assertions enabled. No external calls or model weights are needed for the recorded experiment.

    python -m pip install numpy==2.5.4
    python -B Study81/audit.py trial81 .
    python -B Study81/fallback.py trial81

The audit uses the previous window archives input/{71,74,78}.json and robust/80.json, checks the internal hashes, reconstructs a lower bound with an independent bottom-up solver, verifies the evidence in the recorded page sequences, maps new proposals back to stable queues, and reopens both SQLite files. Study79 provides the original page and portfolio code. New data are 48 histories and 288 newly generated proposals. All other rows are replays. Do not pool the repeated requests as independent samples.

To repeat planning and SQLite execution using the recorded nominations, make a new directory at the same level as trial81. Copy only input.json, memory.json, old.sqlite, design.json, generation-lock.json and both JSONL proposal files there. Install the actual CLI in two isolated folders with Python 3.10.11. No import of both versions in one process.

    python -m pip install --target tools/new sqlite-utils==2.0 click==8.1.8 tabulate==0.9.0 click-default-group==1.2.4 colorama==0.4.6
    python -B Study81/run.py fresh81 tools

To recollect from the pinned mirrors requires the same first-parent depths. ROOT/Run71/repos must contain local mirrors keyed by refs.json, ROOT/Run71/old must contain sqlite-utils 1.12.1 with the other dependencies as above, and ROOT/Run79 must contain the input and robust subdirectories of this artifact. Use a new work directory for data, never overwrite trial81.

    python -B Study81/prepare.py fresh81 ROOT
    python -B Study81/infer.py fresh81 MODEL_FOLDER LLAMA_SERVER
    python -B Study81/run.py fresh81 ROOT/Run71

See core.py for checkpoint file names, runtime.json for pinned hashes and infer.py for the localhost inference configuration. No new download is required for a recorded replay. Model replies can vary by platform. The earlier snapshot and tool approval are controlled inputs, not inferred from output order. There is no production attestation mechanism in this artifact. The tie contract is explicitly asserted and independently checked against the old session. Missing or inconsistent scope requires denial or new evidence. A false positive assertion of trust can break correctness.

## Why a certificate is possible

Number records from zero by decreasing count, then increasing immutable row ID. Let d_i count adjacent ID descents through rank i. Each such descent forces an integer decrease of at least one. Thus y_i = x_i + d_i is nonincreasing. Since all selected x_i are at least 10, every y_i is at least 10 + d_last. Every position with 20 + d_i no larger than this lower bound is guaranteed selected. The remaining unknown selection is one prefix. A revealed count bounds both sides of the queried rank via y_i, even when it does not equal the cutoff. ID order, membership, score semantics and snapshot must all remain valid.

For each feasible prefix b, assign transformed value 20 + d_last to positions before b and 10 + d_last to all others. Subtract d_i to get legal counts, with nonmembers zero. These witnesses obey the tie order. For a page, their observed counts depend only on which queried ranks clear the threshold. Thus an adversary can make even numeric reads no more informative than prefix comparisons. The ordinary minimax recurrence on the remaining interval is tight for this comparison model. The joint planner fixes this minimum worst-case reserve, then minimizes the sum of comparison-tree costs by giving each branch the entire remaining allowance. Any legal first page must permit all its children to finish inside the allowance. Induction on interval length proves the recurrence. This objective does not minimize observed cost under the actual distribution.

Scores contain one row per window and arm. Reserve is worst-case payload, paid is actual payload if queried once, and total is a sum over possible prefix lengths. all_planners_ms is one shared construction diagnostic per window and tie setting, not per-policy latency. The execution harness scores adaptive traces and reconstructs answers from those traces before submitting. Every live write has a revoked mirror. The fallback tests are policy and content tests, not new writes. The exploratory follow-up checks do not change the decision gate.
