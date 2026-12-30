# Study 72 | What changes the queue and what changes the report?

This post hoc diagnostic reuses the Study 71 proposal pairs. The original and reversed prompts have separate local model replies. The balanced assignment samples four of eight intended-first slots for each repository, model and catalogue condition, using seed 72041. No model is called again. Each mapping is paired across policies, versions and commands. There are 624 requests per cell, not 22,464 independent users. Study 71's earlier swap projection is preserved separately.

## Offline

From the repository root, use Python 3.10.11 with assertions enabled.

    python -B Study72/cross.py

This checks the readback of both queues for all 36 cells against the input changes, nominations, grants and saved notes. See output/72/cross.csv. wrong_queue counts wrong destinations even when the note is stale. pending_after_write overlaps the queue counts. exact requires the right change list and destination and a cleared note. The repair/original rows reproduce the four primary contrasts of Table 6A. The matched Leaf and portfolio controls remain in output/71/summary.csv. Run the root reproduce.py to regenerate Figure 5 as output/figures/risk72.pdf.

## Live SQLite execution

Follow Study71/README.md to create RUN/pages.db and install the isolated old and new dependencies. Use the archived input.json rather than fetching a new sample. Create a new empty directory OUT. The script reads the archived Study71 input, flags and both sets of nominations. It uses RUN only for the installed software and the primary page store.

    python -B Study72/cross.py RUN OUT old
    python -B Study72/cross.py RUN OUT new
    python -B Study72/cross.py RUN OUT repair
    python -B Study72/check_live.py OUT

Each process creates fresh rows in a separate local database. Old and new run upsert in 1.12.1 and 2.0. Repair runs insert --replace in 2.0. The final command reopens all three databases and verifies each pair of queue records against both the fresh export and the archived readback. Earlier logs and local databases are never overwritten. Keep raw .db files private. The 512-byte evidence cap, fixed grant, paired request set and trigger stay the same. This design separates update semantics from proposal admission. It cannot estimate the effect of an upgrade on a model's choice of project.
