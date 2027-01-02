# Study 76 | Reusing page evidence across two scheduled screens

This controlled extension is archived separately from the manuscript. It uses public bibliographic identifiers and publication years from the Study64 and Study69 archives. No model, live service, user or network is involved. The two cutoffs are announced to every policy. The same authorized principal and snapshot persist. A future change of evidence scope or revision would require invalidation before reusing any page. This experiment cannot establish safe use across such changes.

## Reproduction
From the directory containing Study76, use Python 3.10+ and a fresh output path. Python optimization (-O) must be disabled because the checks use assertions. The target run used Python 3.10.11. The independent audit used Python 3.13 with NumPy 2.5.4 and NetworkX 3.7. Use Python 3.13 for a single-environment rerun.

    python -m pip install numpy==2.5.4 networkx==3.7
    python -B Study76/run.py . output76
    python -B Study76/audit.py . output76
    python -B Study76/frontier.py output76

The standalone archive includes Study76/results/reports.sqlite. To audit the saved run in the archive, use the last two commands with Study76/results instead of output76. The repository stores tabular results and regenerates SQLite via run.py. Preserve source bytes when checking the original input hashes. Each run uses a new database. All outputs except timing columns should agree for the same inputs. The scheduler source and inputs were recorded locally before scoring. This is an internal protocol on reused data.

## Optimization and controls
A page belongs to one of two fixed views. Each disputed record connects its two possible pages. Let F cover the first disputes and C cover the second, requiring F to be a subset of C. Minimize (m+1)|F| + |C| for m total pages. Since |C| is at most m, the first demand has strict priority. Charge only C minus F in round two. There are no speculative extra first-round reads.

Use two copies of the bipartite page graph. Left vertices on the sink side and right vertices on the source side count as selected. Edges from left to right have capacity above the sum of finite capacities, forcing coverage. Add arcs from cumulative left to first left and first right to cumulative right to enforce inclusion. Every finite feasible cut encodes a nested pair and every such pair induces the stated cost. This certifies a lower bound under the first-round constraint. The pooled column relaxes that constraint and does not describe a deployable sequential policy.

The archived C2 and Leaf provide the first plan. The portfolio tries both view orders of both controls, multi-start greedy and a weighted solver favoring future entries. It scores the exact remaining second demand for each minimum first candidate. Swap then replaces one first page at a time while the exact second cost strictly improves. The generator records cumulative elapsed planning time for each control including preceding portfolio work. These unreplicated Python times are diagnostic and cannot establish relative runtime gains. Selection uses public bands, incidence and the scheduled cutoffs only. Reports store row indices within the original DOI batch. The database grant is fixed and the SQL insert checks it. This is a screen-cost experiment, not an authorization study.

## Read results
summary.csv reports uncapped total demand, counts of pairs on which nested wins/ties/loses, relative reduction with a paired 30-topic bootstrap, then finished pairs and realized reads with a 16-page cap per screen. n_done in pairs.csv counts individual screens completed before the first infeasible screen. The two sets have disjoint DOIs but share topics and source. Do not count the six orderings as independent. frontier.csv is a post hoc sensitivity check for the entire common-cap range 0 to 24. The primary savings versus swap were below 1%, so the paper was left unchanged.
