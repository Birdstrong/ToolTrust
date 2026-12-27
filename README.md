# ToolTrust

**When Can an Agent Reuse a Decision as Tools Evolve?**

[中文复现指南](docs/REPRODUCE_CN.md) · [Data and download links](docs/DATA.md) · [Application and service runs](docs/SERVICES.md) · [Study map](docs/STUDIES.md)

A saved instruction can outlive the arguments that once expressed it. ToolTrust tracks which claims remain current (C1), asks whether the surviving configurations agree on an effect and admit a common call (C2), and identifies the conditions a service must enforce at commit (C3).

This repository contains the replication code and derived data for the paper. It supports both **rerunning decision policies** and **checking archived service outcomes**. A check of recorded outcomes does not launch the original service. See the [study map](docs/STUDIES.md) for the distinction.

## Quick start

Use a clean checkout. Python 3.13 is the tested interpreter for the full offline run. Run without `-O`. No API key, model, Docker container or live account is required.

```bash
git clone https://github.com/Birdstrong/ToolTrust.git
cd ToolTrust
python reproduce.py --sessions-only
python -m venv .venv
```

Activate with `.venv\Scripts\Activate.ps1` on Windows PowerShell or `source .venv/bin/activate` on Linux/macOS. Then run

```bash
python -m pip install -r requirements-lock.txt
python reproduce.py --rerun-joint
```

The first check uses only the standard library. The full check verifies the file manifest, reconstructs outcomes in temporary directories, reruns the joint policies, and writes regenerated tables and figures under `output/`. A successful run ends in `PASS`. For faster repeat runs, use `python reproduce.py` to check the archived joint traces without generating them again. For other platforms use `requirements.txt` if the exact wheels cannot be installed. Keep pip installed for the archived independent requirement checker.

## What to check

| Question | Comparison | Result | Reproduction |
|---|---|---|---|
| Can a choice survive a new binding? | Proposed / mechanical / rebound / direct plus binding | 64 / 102 / 138 / 138 exact orders of 152 | [Retail](Replay/retail_pairs.csv) |
| Does every version have to agree? | Unique profile / raw vector / verdict | 126 / 178 / 254 of 258 | [Compatibility](Replay/mechanisms.py) |
| Which file merits a read? | Fixed / targeted | 128 / 168 exact of 180 at 98 observations each | [Placement](Replay/run_placement.py) |
| Can a single call realize the decision? | Size first / joint / greedy, bundled | 672 / 720 / 720 of 720 | [Joint verification](joint.py) |
| Which approved article sets are exact? | Fixed / targeted over HTTP | 29 / 38 of 48 at 28 year reads each | [HTTP evidence](Records/verify.py) |
| What survives into a new session? | Fixed / targeted on the same proposals | 146 / 187 of 720, grouped by 240 histories | [Cross-session](Study56/check.py) |
| Does two-step planning beat greedy? | Greedy / two-step | 853 / 854 correct of 900, paired p = 1 | [Locked replay](Replay/replay.py) |
| Can the service prevent a stale write? | Reread / conditional field tests | 32 / 8 invalid writes of 64 adverse schedules | [Commit checks](Replay/schedules.json) |

The history-level 95% bootstrap interval for the targeted gain is 4.03–7.36 percentage points. Gemma accounts for 37 of 41 added completions. A field-versioned cache with interval bounds matched the scoped policy in these sessions. Direct initiation used an independently supplied project identifier and completed 214 of 240 unique online histories. It bypasses the proposal requirement. The eight residual Kubernetes failures involved a grant outside the tested object.

## Study scope

PaperMind is a literature management system developed by the authors. These controlled studies used real bibliographic metadata, scripted projects and isolated services. Model output classes, article years, ordinal receipt contents and anonymous event IDs are sufficient for the included comparisons. No user credentials, weights, original model transcripts, full-text papers or service database files are required for the offline checks. The underlying application, gated model files and external datasets have separate terms.

The code and records correspond to a research manuscript. No publication DOI or archival DOI is claimed. Refer to the commit hash you ran, the interpreter, dependency versions, command, and any modified inputs when reporting results. See [data sources](docs/DATA.md) for upstream attribution and redistribution boundaries.
