# ToolTrust • Study 87

This directory covers the additional menu experiments and Supplementary Section 68 (Section 29 of the digest). The original Table 6 still uses the original 624 requests in Study86. Its interventions and those below have different denominators.

## Replay without inference

Use CPython 3.11+ with assertions enabled. Run from the repository root. The replay uses the standard library only. It needs no accounts, API tokens, model downloads or network access.

    python -B Study86/verify86.py
    python -B Study87/verify87.py
    python -B Study87/score.py .
    python -B Study87/contrast.py
    python -B Study87/verify87.py
    python -B Study87/tables.py

score.py uses Study71/input.json and memory.json under the repository root, plus the original Study86/detail.csv in the extracted package. It reconstructs the two content plans for 208 windows and checks their evidence, the exact cover certificates and the stored replies. Each reply drives three separate SQLite trials. A trial resets queue state, performs a conditional update when eligible, and reads the resulting rows and notes back. The known-target arm is a controlled veto using the scripted request. It does not measure how a person would confirm intent. These are in-memory replays, with no fresh CLI upgrade or grant withdrawal.

contrast.py checks that relabeling changes only the two menu lines. It computes paired intervals by resampling repositories. Rows for the subset with neither relevant queue first are exploratory. The two-option menu has no such subset. No multiplicity adjustment applies. For the original Table 6 charges, Study86/detail.csv supplies the recorded host times and planned bytes. The setup charges are projections. A zero in requests_per_manifest denotes an already cached manifest. Fractional per-request charges model sharing. The target check byte prices are assumed and unrelated to the measured local timings.

## Files and units

- protocol.md records the initial Qwen3-8B run. extension.md describes the Qwen3-4B and Gemma replications. The fixed-order relabeling follow-up was added post hoc. lock.json files are local content checks, with no external preregistration.
- probe.py generates every prompt and menu from plans.csv. matched.py builds the extra paired prompts using probe_matched.py. The order array maps displayed positions to logical queue numbers. Zero is the original queue and one is the follow-up. Each response is stored once by job ID in the corresponding model folder. Each paired folder contains 1,248 additional responses. Each unpaired folder contains 3,744.
- out/events.csv has one row per reply with three replay outcomes, first position indexed from zero. The target field records the designed goal. Status distinguishes choices, requests for clarification and malformed answers. A held outcome also includes valid choices over budget.
- out/summary.csv contains 18 all rows, each summarizing three scenarios of 208 requests. Scenario rows and matched rows are separate. Do not sum summary and component rows. For the held rate divide held by n. For first-position frequency divide first by n. Each row reports the expected correct count under uniform guessing and the correct count under a first-position rule.
- out/rename.csv compares stable prompts to the same order with two changed names. Wrong counts use every request in a given subset as denominator. out/matched.csv distinguishes additions and losses. An unchanged parsed response can include two abstentions.
- out/cost.csv reprices the original requests. The extra target charge is assessed after the veto. This tests admission under a shared byte cap, not a ledger of total wire traffic.
- tables.py regenerates Paper87/study87.tex. figures.py updates the two archived vector sources and plots Study86/out/gate_expected.csv. Optional plotting needs Matplotlib and PyMuPDF. Tested locally with Matplotlib 3.11.2 and PyMuPDF 2.1. PDF metadata may vary when rebuilt. Build the manuscript with Paper87/build.ps1 in PowerShell with pdflatex and bibtex on PATH.

## Optional generation on another machine

To preserve the archived evidence, copy the root-level Python scripts, plans.csv and protocol.md to a fresh directory without model output folders. Keep the aliases below. Use Python 3.11+ and a compatible local llama-server on an otherwise free loopback port 19787. Supply paths to the model and executable as the last two arguments. We used Windows, RTX 5070 Ti, llama.cpp build 6100 (65c797c4), Q4_K Medium GGUFs, seed 87117, temperature 0 and a 16-token limit. Recorded model names are Qwen3 8B Awq Compatible Instruct, Qwen3 4B Instruct Awq and Gemma-3-12B-It. Model and runner digests are in each lock file. Model weights and executables are not distributed. Server scheduling and templates can affect fresh generations.

    python probe.py qwen8 MODEL8 SERVER
    python matched.py qwen8 MODEL8 SERVER
    python probe.py qwen4 MODEL4 SERVER
    python matched.py qwen4 MODEL4 SERVER
    python lowmem.py probe.py gemma12 MODEL12 SERVER
    python lowmem.py matched.py gemma12 MODEL12 SERVER

Qwen used 12 slots with 12,288 total context tokens. The initial Gemma launch exhausted device memory before generation. lowmem.py used 6 slots with 3,072 total tokens instead. Gemma logged duplicate beginning-of-sequence tokens in 3,744 original and 1,248 paired generations, versus zero for either Qwen checkpoint. All completions stopped normally. We preserve the observed outputs and avoid ranking checkpoints. The JSON prompt uses grammar-constrained argument generation. The harness emulates the downstream tool. Neither output format is a live autonomous session. The experiment uses three checkpoints from two families, scripted instructions and 13 reused repositories.

