# ToolTrust • Revision 88

This update uses the same recorded proposals, manifest prices and windows as the preceding release. No new model calls or external services are needed.

## One command

Open a terminal at the repository root and run with Python 3.11 or later and assertions enabled.

    python -B Study88/replay88.py

This runs on Windows using the Python standard library. The script verifies the bundle, copies the core study folders in temporary storage, checks Study86, replays all 14,976 stored answers under three SQLite policies, rebuilds 20,000-draw bootstrap analyses, and verifies eight derived CSV files and the two LaTeX inputs against the archive. It leaves the original files unchanged. Temporary data are discarded at exit. Replay verifies the recorded answers, not the generation of new answers on other hardware.

Study87/README.md documents model inference, IDs, protocol locks, limits and the Gemma template warning. Study86 and Study87 are preserved snapshots. Their Paper87 or Revision87 paths describe the original releases. For this release use the command above. Models, simulator binaries and private databases are excluded.

## Rebuild the additions in a working copy

    python -B Study88/analysis88.py .
    python -B Study88/tables88.py
    python -B Study88/figure88.py

The figure command is optional. It needs Matplotlib (tested with 3.11.2). Arial falls back to Liberation Sans or DejaVu Sans. The distributed SVG and PDF retain text. On Windows run Paper88/build.ps1 in PowerShell with pdflatex and bibtex available to compile all variants. Figures 1 to 5 are preserved. The build does not require the model server. Rebuilding PDFs can change metadata and hashes. Audit an unmodified extraction before regenerating.

## Where to check a result

- Paper88/main.pdf pp. 10–12 and Paper88/digest.pdf pp. 37–41. The full supplement uses Sections 68 and 69.
- Study87/out/events.csv contains one line per stored answer. Under paired=False each of 18 groups contains 624 requests from 208 windows. The paired=True rows replace only the labels of two options and use the order from the stable prompt. These 3,744 additional rows are excluded from the content-policy comparison.
- Study88/out/pairs.csv contains the two sets of correct/wrong/held counts, rates, and paired changes for correct, wrong and issued writes. Intervals use 20,000 paired repository draws, matching the original Study71 seed 71091 and repository order. Each draw samples 13 whole repositories with replacement. The endpoints are order statistics 500 and 19,500. Each interval is pointwise. None represents 11,232 independent tasks.
- Figure 6a uses added_ok and added_wrong. Panel b displays wrong_pp with wrong_lo and wrong_hi. Panel c uses wrong_stable and wrong_renamed divided by 208 in Study87/out/rename.csv, k=8 and subset=all. The secondary subset neither_first is described in the text. Study87/contrast.py uses its own documented seed for the matched rename analysis. Holding fixed proposal outputs and regenerating proposals under different labels answer distinct questions.
- Study88/out/price.csv contains 4 policies by 4 manifest charges by 3 target prices. The reuse comparison in out/reuse.csv holds the exact planner and target check fixed. recompute removes saved exclusions, tt retains them, leaf and portfolio are comparison planners with the same exclusions. Zero shares means cached. We reprice the same successful writes and do not treat hypothetical costs as measured traffic. The reanalysis checks all prices and payloads against core/Study71.
- Study88/out/fig6.pdf and fig6.svg are the new figure. Paper88/manifest88.tex supplies Table 6C. Paper88/study88.tex supplies the two additional tables in the supplement. Study88/SHA256SUMS covers this directory excluding itself and optional local figure audit overlays.

