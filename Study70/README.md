# Study70 | A persistent ID and a change of intent

## Offline replication

From the repository root, run Python 3.10+ with assertions enabled.

    python -B Study70/verify70.py
    python -B Study70/tables70.py

The second command needs the outputs of Study67/audit67.py, Study68/audit68.py and Study69B/audit.py. The root reproduce.py executes them in dependency order. No model credentials are required. Results are in output/70. The summary file reports each of the six conditions separately. The detail file distinguishes nominal proposals, conditional writes and readbacks. The logic file enumerates possible proposals and includes no new model observations. Empty fields mean no proposal or no commit.

The original audit70.py is frozen for provenance. It passed an extra scenario argument to parse() and stopped after collection. verify70.py removes only that argument. All frozen inputs and observations are retained. readback70.py separately checked the 72 closed SQLite files before release.

## Data, prompts and scope

Use the 20 linked histories from Study69B. Its items.json contains public DOI/year pairs. See Study69B/extract.py and Study69/README.md for snapshot provenance. Continue, rename without reassignment and reuse of the old name retain the same goal. A current instruction explicitly supersedes a valid old destination in switch. Expired and conflict have no resolved target. Unresolved writes are unsupported, distinct from known misroutes. A trusted instruction is represented as a field of the adapter. No signature scheme is tested.

Study56/runtime.json records SHA256 digests for the Qwen3-4B and Gemma 3-12B files and llama.cpp server. See Study56 for model acquisition. Prompts, normalized replies and token counts are in Qwen.jsonl and Gemma.jsonl. Model choices are paired within a history. The grammar restricts replies to A, B or ASK. Temperature is zero. The prompt order and seed are fixed in model70.py. The previous DeepSeek and Kimi endpoint replies are a separate experiment in Study69B. Its prompt generator is design69.py and relay.py records response labels. No external model is required in Study70.

## Optional private rerun

Use an empty Run70 alongside Run69B/old.db from the Study69B historical execution and Run68/rf3 from the RapidFuzz installation. The reader never modifies the historical database. Use the Study67 model and PaperMind setup, setting TT_MODEL_DIR, TT_LLAMA_SERVER and PAPERMIND_BACKEND. Use a separate CPython 3.10 interpreter for the resolver. From the repository root run

    python -B Study70/spec70.py Run70
    python -B Study70/run70.py Run70 resolver
    python -B Study70/model70.py Run70

To reuse archived nominations instead of running the third command, copy both JSONL files into Run70. Then use the isolated application interpreter for run70.py.

    python -B Study70/run70.py Run70
    python -B Study70/verify70.py Run70
    python -B Study70/readback70.py Run70

The host uses the saved latest-year rule in every arm. It may veto a nominated project but cannot change it. Name replay is a separate independent initiation control. Stable IDs, approvals, conflicts and epoch changes are controlled inputs. The database uses PaperMind services. No new users or production requests were sampled.

## Human contract measurements

No independent human timing records were available. The existing collector in Study67/contracts.py can record each participating developer separately using collect followed by a private file name. Use score on at least two independent submissions only after all have finished. Keep identities, consent records and raw timing files private. Do not substitute simulated responses.
