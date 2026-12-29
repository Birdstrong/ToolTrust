# Study 71 | A release report across sqlite-utils versions

### Offline

From the repository root (Python 3.10 or newer, assertions on), run

    python -B Study71/audit71.py
    python -B Study71/diagnose71.py
    python -B Study71/bounds71.py

These use only the standard library. See output/71/summary.csv (all arms), paired.csv (20,000 whole-repository draws), budget.csv, plans.csv, witness.csv and detail.csv. Timing columns in detail are nanoseconds. Medians in summary use microseconds on applicable stages. latency.csv conditions on successful model-proposed writes. swap.csv is an order sensitivity projection. bounds.csv is a post hoc check of six simple dual packings. The full root command also recreates output/figures/risk71.pdf from Study60 and Study71.

### What is independent

The command is [sqlite-utils](https://github.com/simonw/sqlite-utils), separate from PaperMind. Its 2.0 [change log](https://sqlite-utils.datasette.io/en/3.30/changelog.html) documents the change in upsert. A saved report must clear an obsolete annotation. The CLI runs via Click in isolated processes, with a synthetic queue schema, name schedule and epoch trigger. Both queues can accept a write. The primary run compares commit-only checks with minimum-byte selection without a target gate, then compares matched veto policies. The old verb arm replays the command after verification. It is not an uncontrolled raw model. The same-input control in controls71.py isolates the version contrast.

The 13 repositories have no overlap with Study66. refs.json pins mirror commits. The placeholders httpx, bottle and typer did not produce a revision during acquisition. Download mirrors using https://gitee.com/mirrors/PROJECT.git with git clone --no-checkout, retaining the directory name PROJECT under the private repos directory. Verify the pinned object and at least 256 first-parent commits plus their parents are available. fetch71.py records HEAD at acquisition time and is for a new sample only. No checkout or project code execution is needed. input.json includes the historical change counts with path digests. We do not redistribute source code from these repositories. Only the model name, project, queue labels and a scripted request enter the local prompt.

### Live replication on a separate machine

Use an empty private directory RUN and the commands below from the repository root. The data collector used Git for Windows 2.56.1 and Python 3.10.11. Set TT_MODEL_DIR and TT_LLAMA_SERVER per Study56 to run the local models. For offline nominations copy the two primary JSONL files and the two -swap.jsonl files into RUN instead of starting either model command. A matching lock requires unmodified repository file bytes. Run the two library versions in separate processes.

    python -m pip install -t RUN/old sqlite-utils==1.12.1 click==8.1.8 click-default-group==1.2.4 tabulate==0.9.0
    python -m pip install -t RUN/new sqlite-utils==2.0 click==8.1.8 click-default-group==1.2.4 tabulate==0.9.0
    python -B Study71/common71.py RUN
    python -B Study71/collect71.py RUN
    python -B Study71/cli71.py RUN
    python -B Study71/model71.py RUN
    python -B Study71/run71.py RUN
    python -B Study71/audit71.py RUN
    python -B Study71/controls71.py RUN old
    python -B Study71/controls71.py RUN new
    python -B Study71/swap71.py RUN
    python -B Study71/diagnose71.py RUN
    python -B Study71/bounds71.py RUN

Alternatively copy input.json to RUN instead of collecting from live repositories. Only a private rerun checks raw SQLite files. Each output slot starts with a pending note. The adapter stores a verified link and flags between sessions. It maps the intended logical queue to a fresh slot for each replay. No user traffic, production failures, human confirmations or provider credentials enter this experiment.

### Interpretation

The 208 windows produce 624 model requests and 208 supplied-target controls. Arms, repeated catalogues, swap replies and revocations do not increase the independent sample size. Public page membership and controlled encoding define the charged bytes. Metadata construction, extraction and model inference are outside charged discovery. The journal reports separate database costs. Identical target evidence and write rights apply to the combined controls. A solver can certify the cost of content verification even if an agent picks the wrong queue. The matched Leaf baseline ties correct completions here.

The historical, primary and post hoc checks are separate. The internal hash lock precedes primary runs. It is not a public preregistration. After seeing the position bias we repeated nominations with reversed cards and projected their consequences without more database writes. We also replayed the identical upsert on both versions, and computed simple lower bounds as post hoc controls.
