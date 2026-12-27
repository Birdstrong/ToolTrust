# Optional service runs

Use only disposable copies of these fixtures and services. The default `reproduce.py` command performs no service writes. Start at the repository root. Keep private runtime paths, generated credentials and all live logs outside Git.

## PaperMind source and dependencies

The recorded branch is `changeversion/python310`, with a slash. Use the pinned commit rather than relying on the branch tip.

```bash
git clone --branch changeversion/python310 https://gitee.com/songyaoyap/papermind.git ../PaperMindLab
git -C ../PaperMindLab checkout --detach f7c19e6a6ac0e2e9732a5998c6b3b2f8f07dacff
git -C ../PaperMindLab rev-parse HEAD
```

Use a separate Python 3.10 environment. `Records/requirements.txt` records the Windows application environment, independent of the offline analysis packages. Install the application dependencies in that environment. Follow PaperMind's configuration instructions for local development and use fresh test-only settings. No production accounts or existing application data are required.

### Session replay using the actual item and rule services

```powershell
$env:PAPERMIND_BACKEND = (Resolve-Path ../PaperMindLab/backend).Path
python -B app/replay_service.py ../tt-isolated
```

Choose a new output path. The harness fails if it already exists. It loads the pinned services through `app/adapter.py`, skipping unrelated integrations. It saves the initial items and rules in SQLite, loads them in a fresh process, and reapplies seven policies on five schedules for three models. The grant epoch and receipt are test fixtures. This exercises the local application services without a browser or HTTP. The final checker compares the stored item positions, project, revision and codes with the normalized evidence for all 105 databases. Expected counts are 25,200 comparisons and a 5.6944 percentage point paired gain. An exact empty set still requires a valid receipt.

### New inference, separate from the archived comparison

Copy `Study56` into a fresh sibling directory. Place the files in the [weight table](DATA.md) outside the repository. In that copy set `TT_MODEL_DIR` to the directory of the weights and `TT_LLAMA_SERVER` to the full path to llama-server.exe. Run `python inference.py` then `python normalize.py`. The runner checks hashes and launches each model on loopback, ports 18656–18658, one at a time. It uses four goal/order variants per history, seed 56127, temperature 0, a 32-token cap and the original Qwen no-thinking suffix. Each model has 960 requests. A blank or malformed answer remains a failure.

To write the new results, run `python app/replay_service.py ../tt-new ../copied-study/new-classes.json` from the repository root, substituting the actual path. The extra argument skips comparison to old receipts. The service writes run files in the new directory. Never replace the archived classes or claim that new inference reproduced the original scores without rescoring the new database states. These optional model binaries were not re-run during packaging.

### Paired HTTP imports

Offline audit from the root with `python reproduce.py` checks the original 448 runs, including the 723 ordered database and Redis event identifiers. The script `Records/verify.py` expects its own directory as the current directory. The live harness is Windows-specific and separate.

1. Set up an empty lab directory with sibling `PaperMindLab` and `Records`. Copy the entire Records folder except `events.jsonl`, `recomputed.csv` and generated output. Leave the original evidence intact.
2. In the checked-out frontend directory run `npm ci` and `npm run build`. Prepare Edge, Playwright and an isolated Redis on loopback port 16392. The study used Redis 6.2.14. Reserve ports 33987, 18301 and 18302. Use a dedicated machine or disposable VM with no real user data.
3. Set `TT_LAB_MYSQLD` to an absolute path to the lab MySQL 8.0.46 server executable. Set `TT_ISOLATED_LAB=yes` for this lab process only. From the copied Records directory run `python serve.py`. It initializes a fresh local database directory with a random password, applies the recorded schema adjustment and launches the backend and the frontend preview. It uses the supplied normalized proposals. The UI check is separate from the scored calls.
4. Compare the new `recomputed.csv` with `summary.csv`. Synthetic title and DOI substitutes preserve ordering but may affect application deduplication and validation. The external event stream is timing dependent. A new live run is a replication attempt. The packaging checks exercised the archived HTTP verifier and the separate live SQLite path.

## Kubernetes conditional updates

The optional runner expects a disposable Kubernetes API on `https://127.0.0.1:17443` with a trusted server certificate and a dedicated, empty `tooltrust-lab` namespace. This adaptation replaces the study namespace and uses randomized names. The test identity needs only create, get and patch on test ConfigMaps in this namespace. Do not use cluster-admin credentials or a production cluster.

Install `requests`. Set `TT_LAB_CA`, `TT_LAB_CERT` and `TT_LAB_KEY` to absolute paths to test-only certificate files outside the checkout. In a fresh copy of `kubernetes` set `TT_ISOLATED_LAB=yes`, then run `python local_service.py` followed by `python score.py`. There are 384 schedules including controls, with two objects per schedule. The experiment creates resources. Discard the dedicated test environment afterwards. It checks application-level grants, not native RBAC enforcement. No cluster is needed for the published replay.

## pandas process migration

Use a fresh directory with `launch.py`, `joint.py`, `chain.py`, `protocol.md`, `years.json`, `placement.json` and `verify52.py`. The launcher creates its own lock file. Use Python 3.13 and a separate environment with NumPy, python-dateutil, pytz, six and tzdata.

```bash
python -m pip install --no-deps --target pd2.2.3 pandas==2.2.3
python -m pip install --no-deps --target pd3.0.0 pandas==3.0.0
python launch.py
python verify52.py
```

The processes write sample-specific times. The main analysis uses the file-pair bootstrap from `verify52.py`. Do not treat codecs, orientations or layouts within a file pair as independent histories.
