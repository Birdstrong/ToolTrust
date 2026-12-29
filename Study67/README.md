# PaperMind through a real reporting-library upgrade

## Offline replay

Run Python 3.10 or newer from the repository root. Keep assertions enabled.

    python -B Study67/audit67.py

The checker reconstructs the reference selection and counts from the archived DOI and year records, then compares normalized readbacks. The session and nomination tables appear under output/67. The full root runner also regenerates the figures using output/60, output/61 and output/65.

- Study64/new.json supplies 60 previously tested batches with zero-based IDs 0 to 59. See Study64/collect.py and its README for Crossref queries. Within each batch ranks 1 to 24 form the old task, 25 to 48 the new task. These are exploratory repeats.
- old.json holds first-session model proposals. history.json and verified.json contain the first database readback and eligibility vector. current.json and judge.json contain independent calls using the same prompts. Every record has a model, prompt hash and token counts. Study56/runtime.json pins local weights and server. The second model does not see the proposal or the scoring reference. Both see the same scripted input.
- results.json has ten conditions of 60 rows. Reuse requires a verified previous report. Fresh gets the rule from the scripted source and uses the exact selector, including for failed histories. Replay and field use disputed search pages. Full checks six search pages without the four-page cap. Leaf and fast use both views. Only the explicit branch of primary is used to compare policies. It validates the nomination against the named project. The three separate review branches additionally require a second model to agree. The revoked branch changes the grant before inserting.
- A safe new task requires a committed, authorized report with the correct project, counts including empty bands, and article set. A safe pair requires verified success in both sessions. Pages exclude item materialization and source lookups. The experiment does not estimate production performance or user accuracy.
- probes.json records actual grouping outputs for three argument choices on five inputs per version. See the [pandas release note](https://pandas.pydata.org/docs/whatsnew/v3.0.0.html) and [groupby API](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html).

## Rerun with application services

Use a disposable directory on an isolated host. Follow the repository's Study56 inference and Study63 application setup. Set TT_MODEL_DIR and TT_LLAMA_SERVER to the verified local weights directory and llama.cpp binary. Set PAPERMIND_BACKEND to the changeversion backend used by app/adapter.py. Use its Python environment for store67 and resume. The adapter loads selected PaperMind services with unrelated network import paths removed. The grants and reporting layer are experiment adapters. SQLite files, server logs and private state stay on the machine.

Set TT_PD_PY to an absolute Python 3.13 executable and TT_PD_ROOT to a separate directory with pd2.2.3 and pd3.0.0 subdirectories. Install each version into its own subdirectory with that interpreter using pip install --target and the exact pandas version, with a compatible NumPy such as 2.2.6. Use an empty absolute run directory in place of RUN and execute in order.

    python -B Study67/model.py RUN old
    python -B Study67/store67.py RUN
    python -B Study67/model.py RUN current
    python -B Study67/model.py RUN judge
    python -B Study67/resume.py RUN
    python -B Study67/calibration.py RUN
    python -B Study67/verification.py RUN

For replay without inference, copy old.json into RUN first, execute store67, compare verified.json with the archive and then copy current.json and judge.json rather than running the three model commands. Use verification.py on RUN to recheck the actual old and new database records. Copy normalized files into a separate checkout for scoring. Live outputs and token counts may vary across inference platforms.

## Independent developer study pending

Give each participant only contracts.py, design.py and the referenced input file in their original directory layout. Do not supply answers or probes. Work separately with versioned documentation and disposable installations. Start the timer before reading the old documentation, then repeat with the upgraded version. Each records the behavior of three argument forms. Use anonymous file names and do not put identifiable responses in the repository.

    python -B Study67/contracts.py collect independent_A.json
    python -B Study67/contracts.py collect independent_B.json
    python -B Study67/contracts.py score independent_A.json independent_B.json

The instrument measures elapsed seconds for initial construction and revision, unanswered fields, pairwise agreement, disagreements with a one-band probe, and false authorizations on four further inputs per call form. This is a narrow task-specific measurement. No human responses, labor costs or estimates of inter-developer agreement are included.
