# Study 78 | A release report after a tool upgrade

The standalone package contains Study78/ and data/. Run from its root. No repository checkout, credentials, paper PDFs, model weights or production records are needed for verification. Model outputs are for constructed tasks. This is a follow-up controlled study, not a new deployment. Keep source bytes unchanged and Python assertions enabled.

## Verify the recorded experiment

    python -m pip install numpy==2.5.4 networkx==3.7
    python -B Study78/audit.py data
    python -B Study78/mechanisms.py data

Use Python 3.13 for the audit. Check source and input hashes in generation-lock.json and execution-lock.json, the prior 4,992 commit identifiers, original model replies and actual stored reports. summary.csv splits known and unspecified requests. rejected_faults counts known-target controls only. paired.csv is the primary comparison. contrasts.csv and nominations.csv are secondary diagnostics. The paired interval resamples all 13 repositories, keeping the repeated tasks together. No independent-user inference.

## Execute both real CLIs using the same model replies

Under Python 3.10.11, install each version separately. Use a fresh output folder. Do not import one version in a process using the other.

    python -m pip install --target tools/old sqlite-utils==1.12.1 click==8.1.8 click-default-group==1.2.4 tabulate==0.9.0 colorama==0.4.6
    python -m pip install --target tools/new sqlite-utils==2.0 click==8.1.8 click-default-group==1.2.4 tabulate==0.9.0 colorama==0.4.6
    python -B Study78/replay.py data replay78 tools

The actual Click entry point is invoked for each write in an isolated SQLite fixture. The old version overwrites a pending report via upsert, clearing its note. On 2.0 we use insert --replace. A matched replay uses upsert on 2.0. The fixture gives each trial and intervention an isolated queue pair. Historical memory travels across processes. We refresh a pending copy, not an in-place production database upgrade. The server guard checks an application grant epoch and revision on the database statement. The no_intent and id_only diagnostics run only in this fixture. Logical table rows must match, independent of SQLite binary layout.

## Original acquisition and generation

The original private layout used ROOT/Run71/repos/<repo> pinned by refs.json, ROOT/Run71/{old,new}, and ROOT/Run75/history.json (Study75 archive). The extraction reads git log metadata only. The exact inputs, prior commit list and generated replies are already bundled. Recollection requires the same shallow mirror depths. Different fetch depths may change the available windows. runtime.json lists the exact model and server digests. Only Qwen and Gemma are used. Provide the model files named in core.py and a matching llama-server executable. The 19778 listener is local and is stopped after each model.

    python -B Study78/prepare.py fresh ROOT
    python -B Study78/infer.py fresh MODEL_FOLDER LLAMA_SERVER
    python -B Study78/execute.py fresh ROOT/Run71

Copy the recorded prior-commits.json into fresh for audit when using the same Study75 input. Generation is not guaranteed bit-identical across hardware. Output grammars and exact prompts are in infer.py, core.py and the JSONL responses. Generation inputs and protocol were locked separately before inference. Execution code was locked later, before CLI trials. This was not external preregistration.

## Scope

The historical queue is approved and supplied. Only current nominations are made by models. Card and role arms differ in the requested output and grammar. The labels control has stable keys but omits role annotations. The no_flags diagnostic removes saved eligibility flags while preserving the destination evidence. Direct can initiate from trusted structured intent, a different permission model. The application supplies a current instruction type, verified history link and a signed-choice assumption for switches. The study measures controlled nomination and execution, not human intent inference or implemented digital signatures. Repeated checks of the same submission are not separate tasks. No claim of uniform superiority.

