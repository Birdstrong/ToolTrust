# Studies 79 and 80 | A ranked historical selection

These are controlled analyses, outside the paper. Read the two protocol.md files. For the portable artifact run at its root using Python 3.13 with assertions enabled. The standalone artifact preserves source bytes and the target-machine databases. The code tree alone does not contain the archive inputs.

    python -m pip install numpy==2.5.4 networkx==3.7
    python -B Study79/audit.py input results
    python -B Study80/run.py input robust . offline
    python -B Study80/audit.py robust

Use reports from results/planning.csv for sums of worst-case budgets across distinct windows. results/completion.csv measures actual paid bytes and counts over archived proposals. The gate runs before evidence reads. The first benchmark uses Study71 events for the original order, method tt and live submissions. The second uses Study78 relative nominations with a known intent. No network or inference is needed. The previous static strategy can see the same list but does not exploit its order. The portfolio can exploit the order. Only the latter contrast isolates planning. A minimum worst cost is not a guarantee of lowest realized cost.

To rebuild 79 under Python 3.10.11 using the actual CLI entry points in separate processes:

    python -m pip install --target tools/old sqlite-utils==1.12.1 click==8.1.8 tabulate==0.9.0 colorama==0.4.6 click-default-group==1.2.4
    python -m pip install --target tools/new sqlite-utils==2.0 click==8.1.8 tabulate==0.9.0 colorama==0.4.6 click-default-group==1.2.4
    python -B Study79/history.py input fresh79 tools
    python -B Study79/execute.py input fresh79 tools

Recheck fresh79 with audit.py using the analysis environment. For full 80 recollection, use python -B Study80/run.py input fresh80 ROOT with the same mirror depths under ROOT/Run71/repos, both CLI environments under ROOT/Run71 and ROOT/Run75/history.json. The supplied robust/80.json is pinned for offline planning. The historical order assumes immutable trusted scope and an authorized, nonincreasing ranking. Do not infer this order from an arbitrary ID list. Stable sorting in fixture generation is not a promise that ties disclose a value. New ordered histories grant extra ordinal information, even though their encoded lengths match the old lists. All receipt writes use canonical row order. Study80's timing diagnostic measures the common tree builder and additional constrained planning separately, once per window. It does not time individual policies or remote calls. Measurements and model proposals are reused, not independent live deployments.
