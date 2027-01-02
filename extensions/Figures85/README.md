# ToolTrust · Figures 3–5 · Paper85

解压后在本目录运行。数据和绘图脚本放在一起，无需账户、私有数据库或本地模型。

```bash
python -m pip install -r requirements.txt
python -B verify85.py
python -B plot.py
```

使用 Python 3.10 以上。发布图使用 Windows、Python 3.13.13、Matplotlib 3.11.2 和 Arial。缺少 Arial 时程序依次选择 Liberation Sans、DejaVu Sans，字宽和文件校验值可能略有差异。verify85.py 只用标准库。运行检查时请保持 Python 断言开启。

输出在 output/，包括带文字的 PDF 和 SVG、600 dpi LZW TIFF、320 dpi PNG 及宽 685 像素的预览。PDF 与正文引用文件相同。图 5 预览为 685 × 428 像素。QA 目录中的检查文件不参与绘图。若安装了额外的面板审计工具，可通过 FIGURE_AUDIT_PATH 启用，否则留空。

## 数据含义

- Fig. 3 使用 reuse.csv。每个场景在每种策略下有 192 项任务。a 的实色点表示变化条件，同一行的线连接同时出现的条件。b 是正确完成数，c 是尝试读取规则源的次数，离线时也计入。颜色只区分零与非零，数值以格内标注为准。Field 和 ToolTrust 保留为两个独立对照。
- Fig. 4 使用 budget.csv。每个预算点按同一组任务配对，纵轴是精确策略相对各启发式的完成数差。预算点之间重复使用任务，不能当作独立样本。
- Fig. 5 使用 paired_proposals.csv 和 destination.csv。上排 PaperMind 按模型分组，下排 sqlite-utils 代码审查按队列变化分组。每个系统内以 unit 和 slot 配对。c、d 仅统计原来暂缓、现在执行的提案。e、f 分母分别为所有已执行写入和所有请求。+ Check 使用脚本化的目标否决或已核验的队列证据。两个系统分别报告。
- confirmation.csv 用于复核表 5 的询问成本。1,807 次询问中有 518 次发生在后续撤权的分支。此表覆盖更多场景，不能用它代替图 5 的 288 项固定提案。

## 从实验归档重建 CSV

使用独立工作副本。从仓库根目录运行以下命令，重建绘图输入和输出。

```bash
python -B extensions/Review-Code84/verify84.py
python -B Study60/audit60.py
python -B Study61/audit61.py
python -B Study63/audit63.py
python -B Study64/audit64.py
python -B Study65/audit65.py
python -B Study71/audit71.py
python -B Study71/diagnose71.py
python -B extensions/Figures85/derive.py .
python -B extensions/Figures85/verify85.py
python -B extensions/Figures85/plot.py
```

审计使用存档中的模型响应和测量记录，不向端点发送新请求。Study60 提供复用和确认记录，Study65 提供预算曲线，Study71 提供代码审查提案及执行结果。图中没有合成的误差线或估算的数据点。

## 版式参考

图 3 的条件组合采用 [Nature Methods 图 3d](https://doi.org/10.1038/s41592-026-03270-z) 的点线矩阵思路。图 5 借鉴 [Nature Machine Intelligence 图 3](https://doi.org/10.1038/s42256-026-01334-5) 的双排六面板结构。中列展示离散分组计数，右列展示风险随策略的变化。参考图来自[科研图图库](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&discipline=ai-comp&pattern=quantitative-benchmark)。图形由本包代码和 ToolTrust 数据生成。
