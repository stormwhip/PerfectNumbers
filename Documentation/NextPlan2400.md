# 下一步计划

**3037/3072 闭合，35 片开放，44 个精确键，27 个单键开放片。** 状态为 `INCOMPLETE_FRONTIER`。[现行余集](../Research/Conserved2400/OpenFrontier.json)应与[冻结前沿矩阵](../Research/JointFrontier2400/Shared/Frontier.json)及[本轮增量](../Research/DualKeyBreakthrough2400/Report.md)交叉使用。

## 当前优先级

|优先级|对象|下一项证明义务|
|---:|---|---|
|1| (7,34) | **655** 个第三真格（1253 中已排 598；40 个真次行）。1253 全排即闭合该键，但仍为 0 闭片（与 7:4、7:24 共享两片）。 |
|2| (31,268) | 高次双正余 **58** 格（$\alpha\in\{5,9,13\}$）；另需 $\alpha=1$ 全域（C 的全 α 层 2412+121 已排，仍余约 24535）、单轴域与原点 $(0,0)$。整键闭合即 +1 闭片。 |
|3| 最近的小余域键 | (19,30) 首值 1,2,12,18；(19,46) 首值 6,10,12；(3,12) 首值 1,96；(3,6) 首值 2,156,256；(11,4) 169 首。均需逐首值全域排尽，**不可把条件格数计作整键**。 |
|4| (3,856) | 整键已归约到 E3 一次 Euler；内源从 776、外源从 780 到 856 仍需真实来源位置与 5 的有无分支。 |
|5| 批量方法 | 把 EMIT-SQUARE 与返流—平方补齐推广到其它含未分解粗块的键；用 OrderSlit 型逐 $q$ 阶筛替换 CRT 全窗枚举。 |

(19,222)、(19,276)、[(19,358)](../Research/Root19x358/Proof.md) 与 [(19,432)](../Research/JointFrontier2400/Agents/A/Proof.md) 已完整排除，移出待证计划。旧条件、撤回与发现日志保留为历史证据。

## 批量方法

优先构造同时覆盖多个精确键的联合赋值和丰度势证书；来源输入只能收取一次，输出重数可精确叠加。将 Euler 优惠作为全树唯一预算，允许匿名余块保留为合数；用完整实际指数分区与严格尾界验证每一状态。各层条件排除的数目不可相加作为完整覆盖。本轮已证：同一余商 $H$ 的多种下界只能取 $\max$；EMIT-SQUARE 把"发射者高度"与"平方补齐"合为一个不等式，可直接移植到其它有 $R$-粗非平方块的键。

历史计算分配及双枢轴证书见[详细计划](../Research/UnifiedEvening2400/NextPlan.md)，参见[方法覆盖](../Research/UnifiedEvening2400/MethodCoverage.md)。

## 证明工程与最终验收

1. 从完整 Git checkout 先运行 `python -I -S -B Research/Conserved2400/Verify.py --cold --independent`；随后按历史依赖运行 `Research/Root19x358/Check.py`、`Research/Root19x358/CheckProjection.py` 及历史入口的 `ledger negative`、`full19 full276` 组；保留历史提交原始字节。
2. 完成剩余 44 个精确键，确认全部 35 个开放分片余集为空。
3. 从冻结输入独立复验八根互素类、全部历史基线与新增算术证明；测量固定机器上的 72 小时端到端基准。
4. 依据[完整性审计](../Records/IntegrityAudit20261130.md)处理命名冲突，逐项核查证书、哈希及引用；保留已验收封包的原始字节。

[形式化研究问题](ResearchProblems2400.md) · [合并审阅](../Research/UnifiedEvening2400/MergeReview.md) · [历史计划（PR #16 冻结）](https://github.com/stormwhip/PerfectNumbers/blob/e9e164c2790cb203181592acf4382df5c959a789/Documentation/NextPlan2400.md)。
