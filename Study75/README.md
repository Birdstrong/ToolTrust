# Study 75 | Maintaining exact two-view verification plans

This experiment is separate from the 624 proposed writes and from the earlier joint planner. It tests computation time for the same exact planning question. It does not measure online behavior, database writes or model latency.

## Read the results
* Use results/qpc/summary.csv, phase=all, ref=best. Sum the 12-run medians (one median per trace). Best is the faster of the two warm medians on each trace, chosen with hindsight. The percentage is one minus the ratio of sums, not the average of percentages. See results/qpc/traces.csv for individual traces. Timings are in microseconds in these two files, nanoseconds in git.csv, lit.csv and stress.csv.
* Modes 0, 1, 2 and 3 are cold, retained residual flow in affected components, the same warm solver with a certificate guard, and local repair with fallback. All use the same integer input and source file. The controls are our matched implementations, not timings of third-party releases. The known edge universe is preallocated identically for all methods. Future changes do not enter any decision. Price edits are applied before insertions. No-op transitions are skipped by all.
* results/ contains the frozen input streams and the rejected coarse-clock measurements. Only results/qpc/ contains valid timings. See clock.md. The two sets of per-state costs are byte-identical. The executable hashes are for provenance. No executable is distributed.
* check_git.csv and check_lit.csv contain independent Python costs. The original Leaf with multi-start is run only as an untimed offline diagnostic on snapshots with at most 64 disputed records. Blank entries are not zeros. The size limit was set at audit time to bound runtime and these exploratory counts are not estimates of the primary effect.
* The primary selection gate and stress regimes are in protocol.md. Internally frozen, not externally preregistered. The program returns an in-memory solution. Input preparation, full external validation and I/O fall outside the timer. The cost bound refers to one snapshot, not future costs. A budget, authorization or target change must still be checked independently.
* Historical Git inputs are derived from the pinned mirrors in Study71/refs.json. collect.py records only hashed paths and change sizes. All 384 first-parent revisions per repository match the concatenation of Study71 and Study74 windows. The earlier 64-record truncation is removed. The Crossref input is Study69/cohort.json. Data acquisition and attribution are described in the earlier study guides.
* Study74/summary.csv and models.csv in the parent package are provided as separate context for the earlier completion tie. No inference is used in Study 75.

## Verify the archived run
From the unpacked package root, run "py -B Study75/verify75.py" on Windows or "python3 -B Study75/verify75.py" elsewhere with CPython 3.10+ and assertions enabled. No dependencies beyond the included earlier study modules and the standard library are needed. The checker validates hashes, recomputes all 11965 real-stream minima with the prior Python solver and checks paired intervals. It never runs a downloaded binary. The ordinary root reproduce.py is for the earlier studies only.

## Repeat native timing in a new empty directory on Windows
Copy the three .in files from Study75/results and repair.cpp and stats.py from Study75. From PowerShell:

    g++ -std=c++17 -O3 -static '-Wl,--stack,33554432' repair.cpp -o repair.exe
    foreach ($name in @('git','lit','stress')) {
        .\repair.exe "$name.in" $name
        if ($LASTEXITCODE) { throw "solver verification failed" }
    }
    py -c "from pathlib import Path as P;import json,hashlib;P('lock.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in P().glob('*.csv')}))"
    py -B stats.py

Use the original -O3 compiler switches, without -DNDEBUG. Exact costs must match, timings will differ. Use fresh files only. The timer uses Windows QueryPerformanceCounter. On the target the build used GCC 8.1 MinGW x86_64 and CPython 3.10.11. make.py exposes the Git, literature, scale and seeded fuzz generators. The original collect, make and retime scripts record the two-stage lab process and assume its folder structure. The commands above replay the same encoded instances without access to the mirrors.

