# ToolTrust

**Verifying What and Where Agents Write After Tool Updates**

## Revision 91 · Reproduce the paper

[Six figures and six tables](docs/REVISION91.md) · [中文说明](docs/REPRODUCE_CN.md) · [Source datasets](docs/DATA.md) · [PaperMind setup](docs/SERVICES.md)

A host can expose destination errors by changing which proposals pass content verification. This release pairs the same requests across policies, checks database states and verifies minimum-cost certificates. No account, service, network or model weights are required for the standard library checks.

From a fresh checkout, use CPython 3.13 with assertions enabled.

~~~bash
python -B replicate.py check
python -B replicate.py main
~~~

The first command verifies the file manifest. The second checks archived evidence for Studies 84–91. To run the earlier and exploratory audits too, install dependencies and run

~~~bash
python -m pip install -r requirements-replay.txt
python -B replicate.py all
~~~

These commands run in temporary directories. A successful run ends in PASS. For retained output, use a separate checkout and the commands in the [index](docs/REVISION91.md). Replaying recorded model choices does not reproduce inference. Live services, timing and new model calls have separate requirements. Study numbers are historical identifiers. Many analyses share observations.

## Earlier releases

[Study 73 paired intervals and repository sensitivity](Study73/README.md)

[Study 72 command and order replays](Study72/README.md) · [Historical table and figure index](docs/STUDIES.md) · [Study 71 replication](Study71/README.md)

For a focused, network-free verification run `python -B Study71/audit71.py` followed by `python -B Study71/diagnose71.py`. The full command below regenerates the joint checks and plots. The 624 model proposals are repeated measures on 208 windows. Report held outcomes separately from incorrect writes.

[Study70 | When the same project is no longer the intended project](Study70/README.md)

[Study69B | Cross-version project resolution, two relay endpoints and paired target errors](Study69B/README.md)

[Study69 | Weighted verification, certificates and capped SQLite writes](Study69/README.md)

[Study68 | Hybrid source access, target gates and a second dependency upgrade](Study68/README.md)

[Study67 | Cross-session reports, independent nominations and database audit](Study67/README.md)

[Study66 | Git review histories, exact costs, model targets and safe writes](Study66/README.md)

[Study65 — sparse exact cover, stronger controls and destination choices](Study65/README.md)


## Decision scope

[中文复现指南](docs/REPRODUCE_CN.md) · [Data and download links](docs/DATA.md) · [Application and service runs](docs/SERVICES.md) · [Study map](docs/STUDIES.md)

A saved instruction can outlive the arguments that once expressed it. ToolTrust tracks which claims remain current (C1), asks whether the surviving configurations agree on an effect and admit a common call (C2), and identifies the conditions a service must enforce at commit (C3).

This repository contains the replication code and derived data for the paper. It supports both **rerunning decision policies** and **checking archived service outcomes**. A check of recorded outcomes does not launch the original service. See the [study map](docs/STUDIES.md) for the distinction.

**[Study 59](Study59/README.md)** adds 96 two-project histories, three local models, a matched engineering baseline and conditional Git writes. The original Study56 results are retained.

**[Study 60](Study60/README.md)** adds paired target-selection outcomes, all nine schedules, a scripted confirmation intervention and a coupled-rule diagnostic. The current cross-system comparison reuses its 288 proposals.

## Legacy quick start (through Study 73)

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

[Study61 — Matched reuse controls and minimum page verification](Study61/README.md) includes locked batches, reproducible audits, the local service rerun and figure code.

## Controlled integration study
See [Study63](Study63/README.md) for the PaperMind service replay, strong combined baseline, readback checks, costs and retail extension.

## Exact plans and paired imports
[Study64](Study64/README.md) adds a fresh-record test, early confirmation, presentation-order controls and an independent solver.


