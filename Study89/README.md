# Study 89 · Table 6A and Supplementary Section 70

Run from the repository root. Python 3.10 or newer with assertions enabled. No API, database service or model credentials are needed.

    python -B Study89/replay89.py

This offline check verifies the package hashes, extracts the original recorded proposals and inputs to temporary storage, reads both queue rows and grant epochs, compares the three previously run conditions request by request, and regenerates all three CSV files under out in temporary storage. The expected files must match byte for byte. For the preceding analyses of Figure 6 and Table 6C, run python -B Study88/replay88.py separately. Paper88 contains the two frozen TeX inputs for that earlier check.

## Repeat the writes

Use a fresh environment and an empty RUN/new directory. The target used Python 3.10.11 with SQLite 3.40.1. The following install requires package access. No network is needed for the replay.

    python -m pip install -t RUN/new sqlite-utils==2.0 click==8.1.8 click-default-group==1.2.4 tabulate==0.9.0
    python -B Study89/replay89.py --live RUN

This invokes the sqlite-utils 2.0 insert --replace command through Click on a new local database in a temporary directory. The checker compares the full trial log and logical database contents. The original version transition and proposal generation are documented in Study71 inside core. The follow-up holds the repaired command and grant fixed. It does not rerun inference or the version transition.

## Map from experiment to claims

- raw/trials.csv contains 624 recorded proposals in four conditions, shuffled with seed 8901. raw/reports.db holds two queue states per trial. Each key is trial/queue. An unchanged row contains the previous selection and a pending note.
- out/arms.csv maps to Table 6A. The first bit denotes reuse of old exclusion flags, the second an independent veto on an unsupported destination. The veto has no authority to redirect a proposal. Target evidence stays available when flags are disabled.
- out/effects.csv reports paired changes from left to right. Safe, wrong and issued estimates are in percentage points per request. Charged is a change in content bytes per request. Net is the raw count or byte difference. Pointwise percentile intervals use 20,000 draws of 13 repository blocks, seed 71091. A held request is neither a correct write nor a wrong write.
- out/mixture.csv summarizes the 18 settings in Study88/out/pairs.csv. This compares planners with reuse on and destination checks off. The settings share the same windows.
- The 512-byte allowance excludes the cached manifest and the cost of obtaining intent evidence. The 33.82% saving is relative to no veto with reuse and exact planning held fixed. Table 6C separately charges for the manifest.

The four-cell comparison is a post hoc replay of scripted scenarios with recorded proposals. It measures the consequences of the policies on those proposals. It supplies neither independent new model samples nor user-study data.
