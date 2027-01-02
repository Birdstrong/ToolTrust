# ToolTrust 91 | Evidence index

Use this index for the six-figure manuscript. Study IDs and section numbers in older notes refer to the corresponding earlier revisions. A directory number does not imply an additional cohort. Paths are relative to the checkout root. There are no nested ZIP dependencies.

## Checks in a clean checkout

Use CPython 3.13 (tested on Windows 3.13.13). Keep byte-preserving checkout settings and assertions enabled. On Windows use a short working path. The standard library is sufficient for the first two commands.

~~~bash
git clone https://github.com/Birdstrong/ToolTrust.git
cd ToolTrust
python -B replicate.py check
python -B replicate.py main
python -m pip install -r requirements-replay.txt
python -B replicate.py all
~~~

- check verifies SHA256SUMS. main verifies the latest evidence, including previously recorded readbacks, paired estimates and proof witnesses. It checks archived core and plotting summaries as well.
- all runs main, extensions and legacy in scratch space. The latter two can be run separately by replacing all with the group name. The extension audit includes SQLite checks, recomputed planner decisions and summary comparisons. For legacy results that remain on disk run python -B reproduce.py --rerun-joint on a clean working copy. Use a fresh checkout before further checks.
- For a failed hash, restore that file from the exact commit. Do not regenerate hashes to make an audit pass. For new inference, use separate output paths. Hardware-dependent times and model responses can change. The recorded results are the comparison target.

## From paper to evidence

| Result | Input, audit and interpretation |
|---|---|
| Figures 1–2 | Explanatory diagrams. Study87/figures.py uses the supplied PDF sources in Paper87/figures. Optional redraw needs PyMuPDF and Matplotlib. |
| Table 1 | Study67 and Study68 form the report histories. Study70/tables70.py reconstructs the upgrade comparison. See [Study67](../Study67/README.md). |
| Figure 3, Table 2 | Study60/cases.json and Study61. The 1,344 authorized trials exclude revocations. Counts of returned fields include those trials and revocation trials. |
| Figure 4, Table 3 | Study61, Study63–65, Study69. For proofs see [Study91](../Study91/README.md), cert.json and out/proofs.csv. The 360 tasks share 120 batches. Timing includes a separate run with a witness. |
| Table 4 | Study69B and Study70. Direct ID initiation and veto-only policies have different rights. |
| Figure 5, Table 5 | Study60 and Study71 for paired proposals. Study68, Study70 and Replay/commit.csv for gate tests. Study86/out and Study91/out/added.csv for risk and request types. The 42 additional misroutes under replanning overlap the 54 under reuse. |
| Table 6 | Study71–73 and [Study89](../Study89/README.md) for readbacks, Study88/out for manifest charges and Study91/out/cross.csv for the version control. With the binding repaired, 317 intended writes and 166 misroutes precede the destination check. After it, 317, 0 and 307 holds sum to 624. |
| Figure 6 | [Study87](../Study87/README.md) and [Study88](../Study88/README.md). The 18 menu conditions share 208 windows. Study88/figure88.py draws the figure. |
| Evidence errors and transfer | [Study90](../Study90/README.md), [Study91](../Study91/README.md). Use out/transfer_q4.csv and out/transfer_q8.csv within Study91. Both models see the same 192 requests. No human-participant results are implied. |

Figures 3–5 use [Figures85](../extensions/Figures85/README.md). It includes plotting tables, output files and derive.py. For independent recollection work in disposable copies. Only the live commands below invoke the two historical sqlite-utils packages.

## Datasets and sources

- [Source list and acquisition](DATA.md) covers Crossref, release archives, retail records, time zones, Git, dependency checks, packages and models. [Application guide](SERVICES.md) gives the pinned PaperMind revision and isolated service instructions. External access may require permission. The offline audits work with released fixtures.
- [Study71](../Study71/README.md) documents the original code review repositories. Study90 and Study91 supply additional windows, repository revisions, prompts, transcripts and state exports. Study91/q4/heads.json and q8/heads.json pin Git revisions. Model hashes, download links and the inference command are in Study91/README.md. Source revisions, not moving branch heads, define the samples.
- For repeated database writes install the old and new CLI dependencies into separate directories as described in Study90/README.md. From the root use python -B Study91/replay91.py --live RUN. RUN must contain old/ and new/. This uses recorded nominations, with no model calls. Scripts for fresh inference and live service tests require separate setup.
- [Historical index](STUDIES.md) covers Replay, Records, Supplement, Trial, app, kubernetes, Study56 and later integrations. The earlier program and joint cases are at the repository root. Editing-only releases share previous experiments.
- Study74 and Study75 retain the incremental and solver streams. The folders under extensions/Study76 through extensions/Study82-83 are self-contained exploratory bundles. Each has its own working directory and includes its earlier dependencies. Use the study README within each bundle. Review-Code84 holds a compact evidence audit. These diagnostics are not independent confirmations of the paper.
- Only controlled fixtures, derived outcomes and redistributable records are supplied. Earlier private service logs, private libraries, credentials, licensed full text, model weights and external application source trees are excluded. Simulated approvals are not real participants. The developer protocol in Study90 has no associated human results. Third-party datasets and models retain their respective terms.

