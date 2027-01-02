# Study 90 | Code review, target uncertainty and active queries

See Section 5.5, Section 5.6, Supplementary Section 71 and digest Section 32. Use Python 3.10+ with assertions enabled. From the repository root run

    python -B Study90/replay90.py --previous

This offline command checks file hashes, the preceding Study88 and Study89 comparisons, every link replay, the leave-one-repository-out estimates and native tool traces. It compares regenerated analysis CSVs byte for byte. No model, keys or external services are needed. The paper is in Paper90. Paper88 contains two frozen typesetting inputs for Study88.

## Repeat the SQLite executions

Use a clean RUN directory. The target used Python 3.10.11 and SQLite 3.40.1. Install the two historical CLIs separately.

    python -m pip install -t RUN/old sqlite-utils==1.12.1 click==8.1.8 click-default-group==1.2.4 tabulate==0.9.0
    python -m pip install -t RUN/new sqlite-utils==2.0 click==8.1.8 click-default-group==1.2.4 tabulate==0.9.0
    python -B Study90/replay90.py --live RUN

This mode creates isolated temporary databases. It compares uncompressed link logs and fresh history and report readbacks using the recorded model calls. No writing is performed on public repositories. It does not measure latency or repeat inference.

## Input and result map

- design.md is the internally fixed design. Its SHA-256 is also in both model.json files. This is not public preregistration.
- links.jsonl.gz contains rows [error percent, rotation, window, scenario, ask policy, flip, proposed queue, question, charged bytes, status, queue 0, queue 1]. Queue records contain selection, note and grant epoch. Each cyclic rotation assigns errors by window. Explicit switches override the link. The same 624 requests supply all 500 rotations and two policies.
- out/noise.csv and out/cycles.csv contain means, ranges and results per rotation. Wrong and correct write rates divide by 624. False holds divide by 317. Questions are counts. The conflict-only policy asks a scripted user. A correct approval permits the existing proposal, never a different destination.
- out/leave_one_out.csv uses Study86/detail.csv and Study89/raw/trials.csv. Each row drops 48 requests, keeping both proposals and prices paired.
- heads.json, windows.json, history.json, before.db, model.json, proposals.jsonl, fresh.json and fresh.db describe three projects. The same files under late describe Trio, whose first download timed out. Its repository was fetched separately and transferred to the target. Both blocks use the same script and random seed. Git history is public. The task, card names, labels and switch instructions are scripted. No developer or production user participated.
- out/tools.csv counts calls. out/transfer.csv contains outcomes and charges by repository. cold_open and cold recompute all records without and with a target check. open and checked reuse exclusions without and with that check. leaf replaces only the planner in checked. Empty_ok and empty_wrong are subsets.
- Lookup and clarification are native function calls with local scripted services. The report tool nominates a queue, while an isolated host performs writes. Both the model and host use the verified queue mapping in the fresh run. The 512-byte content budget excludes these calls, manifest acquisition and model tokens.

## Optional new generation

The offline audit uses the supplied inputs. To regenerate from sources, set CORE to the repository root so that CORE/Study71 exists. Use a new OUT for each block. Copy the corresponding windows.json into OUT, without the original replies or databases. Use fresh.py in its original location.

    python -B Study90/fresh.py CORE RUN past OUT
    python -B Study90/fresh.py CORE RUN model OUT MODEL_GGUF LLAMA_SERVER
    python -B Study90/fresh.py CORE RUN replay OUT

The original runtime was llama.cpp b6100 with Qwen3-4B, CUDA and loopback port 19790. Check the recorded SHA-256 values in model.json. GPU execution and tool-call IDs can differ between runs. The exact prompts, returned functions, token usage and observed answers are archived.

For metadata reconstruction use the GitHub owner/repo keys in each heads.json and the pinned revisions, not the latest heads. Clone with git clone --no-checkout https://github.com/OWNER/REPO.git REPO and use CORE/Study71/collect71.py function collect(parent_directory, REPO, recorded_revision) for each non-null entry in file order. Concatenate the windows separately for each block. fetch.py records the original list and is only for a new sample from current heads. Never substitute a new head silently.

