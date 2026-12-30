# Repository sensitivity and figure labels

Run python -B reproduce.py --rerun-joint from the repository root after installing the root requirements. This combined release includes Study 71, Study 72 and Study 73. The original Study 71 public snapshot does not include the later analyses.

For just the paired checks, run the following from the root with Python 3.10+ and assertions enabled.

    python -B Study71/audit71.py
    python -B Study72/cross.py
    python -B Study73/check73.py

check73.py uses original-order Study 72 readbacks after explicit replacement and cross-checks them against Study 71 detail and paired records. The script reconstructs the change list, target and note from the immutable input, verified memory and recorded states. It writes output/73/bootstrap.csv and output/73/loo.csv. The 13 omission rows describe overlapping subsets of 576 proposals, not new samples. Each bootstrap draw samples 13 whole repositories with replacement. It retains all paired outcomes within each selected repository and uses seed 71091, 20,000 draws and one-based ranks 500 and 19,500. Results are percentage-point differences. The correct-write comparison uses the gate, the wrong-queue comparison omits it. The order sensitivity and version checks are separate.

Study73/figures73.py reproduces the revised labels for Figures 3 and 4 from the same data as Study67. Run it after the Study 61 and Study 65 audits. See Study72/README.md for the actual CLI replay. No new model inference or database trial is needed for this sensitivity analysis.
