# CGTD：反例引导的定理发现

CGTD 把证明器未能排除的**条件作用域**作为研究数据，而不是把它们当作整数可行解。底线目标仍是证明奇完全数满足 $N>10^{2400}$；本目录不改正式分片账本，不把有限反例筛查、局部定价改进或一个子轴的排除当作整键闭合。

**续研：** [第二轮成果与一键复验](Round2/README.md)包括根 7 完整首纤维、固定 Euler 的局部回流割和定向开源调研。以下默认命令仍复现第一轮冻结快照。

## 一键运行（Windows / WSL2）

从仓库根运行，使用 Python 3.10+ 标准库，不需要网络、付费 API、求解器或重新编译 C++：

```sh
python -B Research/CounterexampleGuidedTheoremDiscovery/Run.py
python -B -m unittest discover -s Research/CounterexampleGuidedTheoremDiscovery/Engine -p "Test*.py" -v
```

WSL 如无 `python` 命令，请用 `python3`。默认结果写入忽略提交的 `runs/`；可传 `--out DIR`。`--seed` 固定随机实验，`--fresh` 丢弃阶段缓存，`--workers 1` 串行执行，默认两个工作线程调度彼此独立的分析与猜想任务（Python 算术并不保证并行加速）。`--holdout P E` 可重复，默认将 `(3,12)` 和 `(31,268)` 排除在猜想生成之外；没有算术义务的键不伪造测试样本。并行的多次运行应各自使用输出目录。

同一程序可以通过 `--v22 P E SEED TREE` 接受已有证明器导出的树；只接受通过原独立检查器且种子确立该规范键的文件。多个树可重复提供大素数注册表参数 `--v22-registry`（一次指定，对同批树共用）。此接口将合法但未完成的节点与账本、已验的条件排除分开。见[集成说明](IntegrationNotes.md)。

## 输出和可信边界

| 输出 | 含义 |
|---|---|
| `frontier.jsonl` / `frontier.sqlite3` | 结构化作用域；按快照及稳定 ID 查询，历史快照保存在数据库。同祖先覆盖的行不是同一粒度的分区。 |
| `bottlenecks.json` | 作用域内瓶颈、对应证据和已知缺口；不同分母的命中不相加。 |
| `conjectures.json` | 单普通供应者假设；包括量词、接收需求、有限穷举/带种子随机/定向反例和见证。反例只针对记录的局部算术命题。 |
| `projection_ablation.json` | 固定样本的一般条件比较；剔除的是假设的单供应者方案，不是奇完全数分支。 |
| `impact.json` | 固定算术样本上的逐键 $R_k$ 与等权 $V$，只接收独立核验的排除 ID；不计作完整覆盖。 |
| `carrier.json` | 冷验的 `(18,1)` 共同载体必要条件，以及可绑定的 exact 作用域；不是证明树终结规则。 |
| `euler_return.json` | x2 固定 Euler 的次轴局部排除回执；保留高度 2，不能关闭父节点。 |
| `manifest.json` | 运行指纹、种子、代码摘要和结果摘要。相同快照可跳过已完成的分析阶段；尚不支持搜索内循环逐试验续跑。 |

[数学框架](MathematicalFramework.md) · [瓶颈图谱](BottleneckAnalysis.md) · [联合供给证明](SupplyNotes.md) · [后续计划](NextPlan.md)
