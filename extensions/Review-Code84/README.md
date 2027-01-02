# ToolTrust · Paper84

Run `python -B verify84.py` in this directory (Windows can use `py -B verify84.py`). Python 3.10+ with assertions enabled is enough. It checks the SHA-256 manifest and selected results using the included CSVs. No credentials or network are needed. These checks read archived measurements. They do not launch new agents or benchmark your hardware.

The core studies are in the repository root. The extension is in ../Study82-83. See [Revision 91](../../docs/REVISION91.md).

| Manuscript | File under evidence | Interpretation |
| --- | --- | --- |
| Tables 2 and 5A, Fig. 5 | 60/supplied.csv, transitions.csv | Authorized client trials and a separate 288-proposal comparison. The stable condition counts once. |
| Table 3B/C, Fig. 4 | 65/plans.csv | The fresh unit-price set has 360 decisions. Leaf attains the same cost. |
| Results 5.2, Supplement 58 | 69/paired.csv | 528 uncapped validation medians, summarized across topics. Capped completions are a separate endpoint. |
| Table 6, Fig. 5, Abstract | 71/detail.csv, paired.csv | Pair by window and scenario, omit supplied queues and revoked grants for the primary comparison. Twenty thousand draws resample 13 repositories, keeping the 208 windows and 624 proposals together within repositories. |
| Discussion 6.2 | 71/bounds.csv, budget.csv | Supplied queues only, 208 windows. For latency use only successful model proposals in detail.csv. |
| Supplement 64 | 75/git.csv, lit.csv, stress.csv | High-resolution measurements under core/Study75/results/qpc. Each trace uses the faster median of the two warm controls. |
| Supplements 65 and 66 | 83/paired.csv, 82/summary.csv | Ranked plan construction and an independent nomination intervention with known targets. |

