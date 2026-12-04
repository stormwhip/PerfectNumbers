# 跨键公共方法审计（2400 前沿）

**结果：**`(3,12):B` 有序子支 47 的 352 个尺寸内偶指数只余 **18、30、42**；子支仍 OPEN。圆分修正与六个外发射者条件窗口可冷验。六条披露的丰度守卫都成立，但在所测的 151 棵真实历史树上没有净新增剪枝。没有新增完整有序子支、首纤维、键或分片。目标 `N>10^2400` 仍未证明。

## 冻结范围与资源

远端 `main` 基线 **`1e355144a610c172ce10f0c9dd56f81965b2a24d`**（2026-12-04 13:38:12 +08:00）。Gemini 输入报告冻结在 `aea258fc758929896ef5305cc2eacf5fca03d5a2`，没有单独随附原始跑批日志或完整 12 条守卫表。主仓库 [本地检出](<E:/PerfectNumbers/PerfectNumbers>) 的 `main` 当时仍是 `36722a75b2e8566fa4fb1dd1658811d30315a7e8`；只 fetch，未切换或更新该检出。独立位置是 [research-aoe-cross-key](<E:/PerfectNumbers/research-aoe-cross-key>)，同名分支从远端最新 main 创建。

创建前其余 worktree（只核对路径、分支和 HEAD，不进入其研究输出）：[audit-p718-cold](<E:/PerfectNumbers/PerfectNumbers/.agents/worktrees/audit-p718-cold>)（`c42cd37`，detached）、[research-p19-i00006-1918](<E:/PerfectNumbers/PerfectNumbers/.agents/worktrees/research-p19-i00006-1918>)（`aea258f`，保留）、[research-p7-i00007-718](<E:/PerfectNumbers/PerfectNumbers/.agents/worktrees/research-p7-i00007-718>)（`7708afb`）、[research-proof-tree-v23](<E:/PerfectNumbers/PerfectNumbers/.agents/worktrees/research-proof-tree-v23>)（`31d5519`）。启动前主机 32 逻辑处理器、一次 CPU 读数 8%，已见 Python 与 WSL 进程；未介入这些进程。两位子智能体各在独立研究子目录，计算用有界单进程试点，没有启动大型分解、修改其他工作树或使用付费第三方 API。基线树未跟踪 `AGENTS.md`，本地根与上一级也未发现该文件。

已核对[状态](../../../Documentation/CurrentStatus2400.md)、[一般理论](../../../Documentation/GeneralTheory2400.md)、[当前开放账本](../../P7I00007/OpenFrontier.json)、[求解器概览](../Readme.md)、[条件关闭](../Closure/Readme.md)、[V23 合同](../ProofTreeV23/Proof.md)、[初审](../GeminiAOEReview.md)和[文献原审](../../Dec04Frontier2400/LiteratureAudit.md)。本地整数账本复算：**3,041 / 3,072** 片闭合，31 开放、38 不同键、25 单键片、41 关联；保持不变。GitHub [PR #38](https://github.com/stormwhip/PerfectNumbers/pull/38) 的状态为 `MERGED`，合并号 `698fc0a2f14f6c033e5c5886d86c16587785a32a`，已经是基线祖先；其 14/22 有序条件子支与当前账本是不同层级。

## Gemini 关键声称：复验与边界

| 条目 | 本轮审计 |
|---|---|
| AOE-1A 一般 `2d`、Jacobi、`2^m` 倍 | `2d` 当且仅当 `d` 为奇数时给出所证明的一般模数；一般为 `lcm(2,d)`。二次条件依原子真实来源，必须剥离指标素因子，只对奇指标底应用。去重并区分恒定与活跃字符后，只有完整周期单位类的保留比例结论；复现三个 50,000 候选的计数，**不是**速度实测。 |
| V23 同输入 | 在 `(13,6):f=4` 与 `(19,30):f=12` 冷验：前者根下界 `+0.213` 位，后者无根下界收益；两套单轴投影的各自排除掩码不变。QR 版更慢（发现约 0.143 对 0.068 wall 秒，验证约 0.150 对 0.072 wall 秒），不接入 stock。详见[原子报告](Atoms/Readme.md)。 |
| AOE-1B：六键外位窗口 | 完整扫描至 `2·10^8`，重现 6 个条件界 `676/606/461/455/345/335`。相对**同口径裸外发射**界是 `5/5/4/4/3/3` 档，而不是报告把总 `s` 界当对照得到的 33–101 档。根 13 已有若干更强的不同条件结果，`(13,618)` 旧奇重非 Euler 因子证据亦可在同口径下改善；不把试点叫作最强。没有内发射者窗口、`10^12` 级扫描或全键结论。 |
| AOE-2：阶感知尾、signed dual、子支 47 | 尾部不等式是充分条件，不是旧理论有误的反例；逐阶 / LTE、指数尾、未知 Euler 必须分别上界。已在真实 **固定 Euler** 状态重建 47 全指数和每条可用尾行（见下）；没有验证任意空缺 Euler 的统一扩展，也不采用约 255 位的历史缺口作为证据。 |
| AOE-3：12 条守卫、共枢轴 | 正文披露 6 条，全部独立成立；示例 JSON 分数错误，应为 `1268046/591185`；其余 6 条无从重建。42 个真树命中已被 stock 关闭，零后代省略；五键公开残余首纤维根也均零命中，未展开其后代；见[守卫报告](Guards/Readme.md)。`398581^{102,108}` 只在指定成对条件分支共享，不能把前驱的指数或 Euler 位置带过去。 |
| AOE-4：CHGN 多重除子有限窗 | 核对[原作者摘要](https://eprint.iacr.org/2004/339)的互素、`λ>1/4` 和解数复杂度条件，及[仓库原审的正文核验](../../Dec04Frontier2400/LiteratureAudit.md#L5-L11)；不拿渐近阈值或解数阶当有限实例运行时间。若 `r^m|Z`, `gcd(Z,s)=1`, `r=x₀+sw`, 则 `r|f(w)`；`m·ceil((u−i)/m)+i≥u` 保证每个原始格行（`i<u`）在真解处有 `r^u` 整除，`i≥u` 用 `f^u`。只有非零整数成员、严格范数和**完整整数根/窗口覆盖**才足以排除。已有 [Repeated612](../../CHGN2400/Repeated612/Readme.md) 实例；未创建批量跨键 CHGN 排除，LLL 失败保持 OPEN。 |

文献前提方面，[Zelinsky 原文](https://arxiv.org/html/1810.11734v3)的 `p_(k−1)`、`p_k` 是全数实际排序，不能把最强二素数积界用于任选两颗块因子；本轮六键外发射证书完全不用这些大素数理论。已有 Nielsen/Clayton–Hansen/Ochem–Rao 的作用域以[文献原审逐项出处](../../Dec04Frontier2400/LiteratureAudit.md#L13-L43)为准；没有把这些定理加进新增叶证书，亦未独立重做所有文献的主证明或开源代码许可审计。

## 47 子支：完整指数域，未完整关闭

精确种子 `3^12·398581^108·797161^1`，Euler 固定于 `797161`。47 必有；原有序语义是禁止**该列表中更早的候选**，外加规范根禁素 `{7,11,13,19,31}`，不是随意按整数阈值禁素。`37|σ(47^a)` 当且仅当 `3|a+1`，排 118 项。严格尺寸尾以上不可行；尺寸内 352 项先直接以禁素和饱和位排 198（含上述 118）。余 154 项中，三种同域松弛分别证 86（无边）、138（一跳）、151（两跳及重叠限制）；这些计数不可相加。冷验按指定整数权重重算，每个接收者最多单独收费一次。如受迫接收者本来就在可选正分菜单，只限制该菜单的**原有最大值**，不能再买一份。超可见范围的普通行由 V22 完整 Hensel 余类控制；一条留在菜单的尾底 `159738511301` 并未丢弃。未证明素性的因子不进价格；固定 47 高度之外，每个可选发射者最多取一个指数。

[子支证明与剩余值](Edge47/README.md) · [冻结证书](Edge47/Certificate.json)（47,280 B，格点发现约 16.9 CPU 秒，冻结复验约 12.2 CPU 秒）。扩大 `a=42` 的权重范围仍无正余量，不再重复相同网格。后续先考虑只对三个未决指数做接收者精确高度分离或更紧的供给上界，成功后才迁移到 41、43 等节点。当前全路仍 **14/22**，不是 15/22。

### 有符号计价的可迁移条件

1. 若各正向目标的认证上率和是 `ρ≤1`，对任意普通行 `r>L`,`a≥2`，有 `w≤γ log(L/(L−1))−(1−ρ)·2 log L`；负价项只能在取**上界**时舍去，但需求侧用其真实等式及符号方向。此尾条件安全，不能从粗尾的一个松弛数值断言旧理论被证伪。
2. 接收者在未固定 Euler 的模型中不能默认偶指数；必须证明它非 Euler，或为该真实 Euler 身份分支并重算单槽成本。若用 `max(0,cost)` 或把未保留行当零上界，须先证明其真实约化分非正（只知没有正流不够：丰度可能仍使约化分为正）；例如无正流的 `37^2`，适当增大 `γ` 就有 `γ log I(37²)−2 log 37>0`。第二跳用固定第一高度与严格更高高度析取，取较小安全价；仅有部分因子不能暗示第二层接收者不存在或唯一。
3. `(13,6):f=130` 复算钉住 `d₁₃=6,d₅₂₂₉₀₄₃=129`；`log₁₀X≈880.07855`、`log₁₀D≈873.39489`、`log₁₀(XD)≈1753.47344`，而报告给裸合计约 1746.76。报告 439 位的**余供给**诊断既未附完整权重/同口径比较，也不是整状态下界。仓库 [ExactPricing](../../ExactPricing2400/Proof.md#L53-L63) 已具同一成本池的逐阶 Hensel、安全深度尾和外位 Euler 消融；在该纤维它提升外位列，但最优松弛由显式 Euler 达到，因此整状态最强证书没因这项局部改价而提高。本轮不宣称替换了它。

## 冷复验入口

从独立仓库根，标准库 Python 3.11+，不加 `-O`：

```text
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Atoms/Tests.py -v
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Atoms/FilterCensus.py
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Atoms/Replay.py Research/OpenSourceSolverResearch/CrossKeyAOE/Atoms/stock.json
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Atoms/Replay.py Research/OpenSourceSolverResearch/CrossKeyAOE/Atoms/qr.json
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Atoms/Exterior.py
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/Replay.py
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Guards/Check.py
python -I -S -B -X int_max_str_digits=0 Research/OpenSourceSolverResearch/CrossKeyAOE/Guards/Measure.py
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Guards/OpenRoots.py
python -I -S -B Research/P7I00007/Ledger.py
```
