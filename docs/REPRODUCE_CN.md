# ToolTrust 复现说明

## Revision 91

请先看 [六图六表与数据来源](REVISION91.md)。在 GitHub 完整下载并解压，或用 Git 克隆，进入含 replicate.py 的根目录。用 Python 3.13，不要启用 -O。无需密钥、模型、Docker 或在线账号。

~~~bash
python -B replicate.py check
python -B replicate.py main
python -m pip install -r requirements-replay.txt
python -B replicate.py all
~~~

第一行核对文件哈希。第二行用标准库复核 84–91，包括 624 条提案、360 个证书和跨版本记录。最后两行安装依赖并加跑早期主实验和扩展审计。出现 PASS 表示对应离线复算通过。脚本在临时目录执行，结束时清理。若需持久化早期输出，请在独立副本中运行 python -B reproduce.py --rerun-joint。

新模型推理、真实服务启动、硬件计时分别参见 Study91/README.md 和 SERVICES.md。外部仓库可能需要访问权限。本文使用脚本请求，未发布私人账户、全文、授权令牌、生产数据库或模型权重。受控回放不代表真人用户研究。实验编号沿用原始目录，纯排版版次不对应新实验。

## 早期复现入口


先按 [实验与表图索引](STUDIES.md) 找到要核查的结果。[数据来源](DATA.md) 列出了各数据的固定版本、链接、采样和替代字段。[服务部署](SERVICES.md) 说明了如何启动独立应用实验。

## 先核对新版的跨系统结果

从仓库根目录依次运行 python -B Study71/audit71.py、python -B Study71/diagnose71.py 和 python -B Study71/bounds71.py。结果在 output/71。离线复算使用已归档的回复和数据库终态。重新执行真实命令请参照 Study71/README.md。以下保留早期实验入口。

## 一、核对历史跨会话实验

```powershell
git clone https://github.com/Birdstrong/ToolTrust.git
Set-Location ToolTrust
python -B reproduce.py --sessions-only
```

只需 Python 标准库。该命令读取 240 组历史、三个模型的 2,880 条回答类别和 105 份数据库的脱敏回执，重新计算七项策略、五种业务条件下的 25,200 个结果。三种模型共享同一组历史。固定顺序与目标相关检查均查了 113 次年份，正确完成从 146 提升至 187，按历史整簇抽样的增益区间为 4.03 至 7.36 个百分点。

## 二、复算正文及补充实验

建议使用 Python 3.13，以普通用户权限运行。Windows 下可直接调用虚拟环境的解释器，无需修改脚本执行策略。

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -B reproduce.py --rerun-joint
```

macOS 或 Linux 使用 `python3 -m venv .venv`，将上面两条命令的解释器换为 `.venv/bin/python`。依赖下载失败可先检查 Python 版本和平台，确需更换时使用 `requirements.txt` 并记录实际版本。保留 pip，不要加 `-O`。默认复算不需要 GPU、模型、数据库服务器或 API 密钥。

- 终端最后出现 `PASS` 表示程序中的核验项通过。`--rerun-joint` 会从头运行联合判定并核对 22,680 行记录，忽略耗时差异。去掉此参数时会验证已保存轨迹。
- 在 `output/figures` 查看图 2 至图 7。图 1 是概念示意。所有指标按各自试验单位解释，不能把多模型、重复情境和不同预算简单相加。
- 表 6 先核对 48 个批准条件下的提案，再核对包含拒绝与等待的 448 个工作流，以及数据库和 Redis 的 723 个事件。表 8 和表 9 使用的是另一批会话。
- 若提示文件校验失败，先检查换行和改动。交付版用 `SHA256SUMS` 核对代码和输入。要修改算法，在新分支保留原版校验记录，使用单独的工作副本，明确记录变化。不要将新结果写回原实验。

## 三、从应用源码重跑 PaperMind

先下载 [PaperMind](https://gitee.com/songyaoyap/papermind) 的 `changeversion/python310` 分支，固定版本为 `f7c19e6a6ac0e2e9732a5998c6b3b2f8f07dacff`。按 [服务部署说明](SERVICES.md) 准备单独的 Python 3.10 环境和本地测试配置。不要连接已有科研用户数据库。

```powershell
$env:PAPERMIND_BACKEND = (Resolve-Path ../PaperMindLab/backend).Path
python -B app/replay_service.py ../tt-isolated
```

输出目录必须不存在。该命令执行应用规则与文献服务，读取脱敏提案，在新的 SQLite 副本中写入和核对终态。它不需要重新推理。若需要新模型响应，参考 [权重文件及哈希](DATA.md) 和 [推理步骤](SERVICES.md)。HTTP、MySQL、Redis 与浏览器属于另一条独立路径。

## 四、数据边界

使用了真实工具服务和文献元数据，账号、目标变更、审批及撤权是受控安排。为了保护隐私与数据使用边界，公开版提供派生数据、逐例策略和必要的匿名结果。历史提示、论文全文、原始数据库、密钥、部分早期探索实验和未脱敏的系统日志不在仓库中。复算不能替代新样本验证。
