# ToolTrust | Ranked report verification and destination proposals

Run these commands from an extracted copy. The recorded audit requires Python 3.13 with NumPy. The raw data, hashes, SQLite databases and scripts are included. Enable assertions. No model, private account, network or external Git mirror is needed for this path.

    python -m pip install numpy==2.5.4
    python -B verify.py

The script first checks archived bytes, then checks prompts, recorded nominations, logical token charges, retries, the untouched queue, pending notes, selection and grant revisions. It reconstructs the exact budget and the second objective and computes repository-paired intervals from timings. Generated reports go to checked82/ and checked83/. See Study82/protocol.md, Study82/challenge.md, Study83/protocol.md for the original internal decisions. The challenge followed inspection of the main sample. Algorithms were developed on the Study71 windows. The 48-window replication set shares source repositories with the 36-window timing test. No public preregistration is implied.

## Code

Study82/policy.py defines the evidence and binding conditions. infer.py and probe.py use one local endpoint at a time. The two scripts execute.py and execute_probe.py issue real CLI writes. The equivalent wrapper is intentionally an alias and the direct initiator has broader authority. A feedback response is a separate stateless proposal. A user's hold cannot be overridden. Only model requests for clarification can be resolved this way. The primary decisions file has a strict sensitivity indicator for no retry after model ASK. In the post hoc probe file this column instead flags success on the first call. The unified first_success column is in Study82/results/challenge.csv. The historical Study81 responses are reused in diagnostic trials. Trial records 81 and 82 are not independent replications over new tools.

Study83/bench.py benchmarks the exact decision rule and two ablations. Study83/fast.py implements the new routines. The old list contains ordered identifiers but no counts. A trusted snapshot, completeness, unchanged scoring and tie order are inputs to the exercise. Changing any of them calls for a fresh check. The optimum is defined for the comparison tree. Each reachable boundary is checked. Actual numeric responses may shorten that path. The floor timing performs less work than the complete solvers. The timer excludes model inference and writes. The postprocessing audit also checks 2,000 fixed-seed generated examples. The database authorization mirrors test a changed epoch of an existing grant. No claim is made about deleting grant rows, distributed writes or real users.

## Optional live replay

Use Windows Python 3.10.11 and a new working copy, with two isolated installations. One process may import only one sqlite-utils version. Replace python with the matching executable.

    python -m pip install --target tools/Run71/new sqlite-utils==2.0 click==8.1.8 tabulate==0.9.0 click-default-group==1.2.4 colorama==0.4.6
    python -m pip install --target tools/Run71/old sqlite-utils==1.12.1 click==8.1.8 tabulate==0.9.0 click-default-group==1.2.4 colorama==0.4.6
    python -B replay.py tools

This runs all SQLite writes and timing from the locked history and recorded prompts in a new live/ subdirectory. The replay wrapper keeps the input archives intact. Audit that run separately with Python 3.13.

    python -B Study82/audit_probe.py live/trial82 live/trial81 live/checked82
    python -B Study83/audit.py live/trial83 live/trial82 live/checked83

Times are hardware dependent. The original experiments used Python 3.10.11 and a local llama.cpp server. For a model rerun, create a separate empty work folder with trial81 as its sibling to a fresh trial82. Copy the five locked starter files from trial82 (input.json, memory.json, old.sqlite, design.json, generation-lock.json). From the extracted archive root run Study82/infer.py WORK/trial82 MODEL_FOLDER LLAMA_SERVER, then Study82/execute.py WORK/trial82 tools, then Study82/probe.py WORK/trial82 MODEL_FOLDER LLAMA_SERVER and Study82/execute_probe.py WORK/trial82 tools. Use python -B before each command. The exact GGUF filenames and SHA-256 digests for the checkpoints and executable are in Study82/core.py and runtime.json. Weights and binaries are not distributed. Different builds can change generations.

## Inputs and provenance

For offline replay use the frozen input.json files. Each row encodes commit position, a shortened path digest and churn. To rebuild these histories independently, provide ordinary local mirrors of the pinned repositories under ROOT/Run71/repos/NAME. Non-null pins are in refs.json. sources.json gives origin URLs. First-parent ancestry must reach the pinned commits. No repository code executes. Provide ROOT/Run71/old and ROOT/Run71/new as above. Place archived input/, robust/ and trial81/ under ROOT/Run79, then run each prepare.py with a new output path and ROOT. For Study83 the preceding trial82/input.json must also be present in ROOT/Run79. The scripts skip 804 and 984 first-parent commits, respectively. Only the first 64 textual Python changes in each 15-commit window are used. If a full mirror exposes more history than the pinned mirror, compare the resulting identifiers to the stored files before interpreting results. Study81 is a historical input, not a new score. All trial databases contain controlled reports and generated queue identifiers. Avoid combining totals from cost tests, alternative arms and counterfactual replicas.

