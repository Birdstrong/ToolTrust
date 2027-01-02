# Study 74 | Incremental and shared verification

From the repository root run python -B Study74/recheck.py. It imports the original Study65, 69 and 71 solvers and verifies the recorded proposals against controlled SQLite snapshots in temporary storage. This extension is exploratory. No production database or model credentials are required. See protocol.md for the fixed design, data/ for the input and observed records, verify74.py for the readback checks and analysis74.py for the tables.
