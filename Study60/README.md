# Study 60 • Confirmation before an import

Run from the repository root with CPython 3.10+ (no -O), without network or credentials. Keep file bytes intact. The first two commands require only the standard library. Plotting uses the project's Matplotlib environment.

    python -B Study60/audit60.py
    python -B Study60/coupled.py
    python -B Study60/figures60.py

The full reproduce.py entry point runs all three. See output/60 and output/figures. The plots use aggregated CSVs. The commit panel is the replacement for panel c in the manuscript artwork. The two other plots are targets60 and models60. Existing panels a/b are carried over from the manuscript. Optional NATURE_QA points to a local directory containing audit_panel_alignment.py for developer checks only.

## What was measured

The [Study59 protocol and source instructions](../Study59/README.md) cover the 96 histories, 1,440 original model outputs and 62,208 archived trials across policies. No model was queried again. The cases are scripted with real article metadata. Two writable projects are represented by an application test adapter. A wrong receipt may have no added items. Score by intended project, receipt and articles. The rule source, discovery fields, scripted yes/no answer and transaction checks are distinct.

- supplied.csv and requests.csv audit the 1,728 trials per supplied-target policy. Sum success and request separately. Each saved request is linked to full_only or adverse_stopped.
- format.csv, selection.csv, transitions.csv, matrix.csv and model_ci.csv cover target selection. Filter the transitions by stable for the primary comparison. nine.csv gives all-schedule rates and separate cost totals. environment.csv and environment_models.csv cross original structured proposals with all nine schedules. ledger.csv contains all four compared policies. The field 'queries' is a string of field indices. Preserve leading zeroes.
- paired.csv uses a common history as the sampling unit. Up and down count histories with positive and negative net changes. The rate columns divide by trials and multiply by 100. Cost differences use counts, not these columns. Intervals are pointwise, post hoc, 20,000 draws. Use 96 histories, never 2,592 independent samples.
- confirmations.csv and confirm_events.csv audit the six-arm follow-up. Only perfect denotes measured service outcomes. The noisy and unavailable sensitivities are offline. Every approved action must match a previous unconfirmed receipt. No correction of a project ID is possible. The unconfirmed arm was archived earlier, not rerun in this block. latency.csv reports local elapsed microseconds across all attempts, including stops and scheduled revocation. It excludes inference, user wait, setup and readback. These are single-run descriptive records.
- coupled.csv, coupled_trace.csv and coupled_pairs.csv test latest eligible only, no submissions. Component checks consider the cutoff, then apply the same joint release test as every control. Joint counts uniformly weighted configurations resolved by the next reply. Greedy maximizes expected cross-label edges eliminated. The exhaustive check searches for a disagreeing configuration with the same reply. Ties prefer fewer returned fields, then fixed field order. A tie in resolution is not a planner win.

## Fresh isolated service execution

Use the pinned PaperMind checkout and backend dependencies in Study59. Set PAPERMIND_BACKEND as described there. On the tested Windows setup use the backend Python interpreter. Choose a new empty location outside the repository, with the last directory not yet created.

    python -B Study60/confirm.py history ../private-confirm60
    python -B Study60/confirm.py run ../private-confirm60

These commands create a seed database followed by 15,552 isolated SQLite trials. The second command reopens the database and validates the actual saved state. Compare private-confirm60/confirmation.json with the released Study60/confirmation.json ignoring 'us' only. Run the command below to compare every other field.

    python -B Study60/check_export.py ../private-confirm60/confirmation.json

Optional direct check of the earlier raw service databases (fixed.db and models.db) for an operator holding them locally:

    python -B Study60/confirm.py prior ../private-service

The manifest frozen.sha256 records the pre-run inputs and driver for this extension. It is an internal freeze after the preceding results were known. Offline analyses and figures were prepared later. Never publish the service databases, user accounts or transcripts. A successful replay is not an independent deployment.

## 中文使用说明

按首段三条命令顺序运行。主表看 supplied.csv，模型环境交叉看 environment.csv，逐条变化看 transitions.csv，确认策略看 confirmations.csv 的 perfect 行。先检查预算再询问的策略对应 feasible。wrong 是错项目回执，empty_wrong 是其中未添加文章的数量。gate 表示服务实际拒绝，prestop 表示撤权场景下在提交前停止。不要将这些条件计为独立用户。复跑实际数据库请单独配置 PaperMind，禁止连接生产库。

