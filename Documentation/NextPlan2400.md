# 下一步计划

**3037/3072 闭合，35 片开放，44 个精确键，27 个单键开放片。** 状态为 `INCOMPLETE_FRONTIER`。[现行余集](../Research/Conserved2400/OpenFrontier.json)应与[冻结前沿矩阵](../Research/JointFrontier2400/Shared/Frontier.json)及[本轮增量](../Research/Conserved2400/Report.md)交叉使用。

## 当前优先级

|优先级|对象|下一项证明义务|
|---:|---|---|
|1| (7,34) | 两个高指数键 (7,906)、(7,486) 均已完整排除。低指数键仅余首值 1、16、22；沿[余域与依赖](../Research/Conserved2400/E/Report.md)做有序子分割与跨根森林复用。 |
|2| (31,268) | 承接至少五个普通高底、无 3 至少 17 个的条件结果；继续完整分类匿名来源及共享返流。 |
|3| (3,856) | 整键已归约到 E3 一次 Euler，区分发射源在母块内外；任意乘子、两种发射位置均已排到 775。对余下深度再按实际来源位置和 5 的有无分支，不把单一终端上的全乘子证明外推为整键。 |
|4| (7,34)、(7,12)、(31,2) 与低指数族 | 从当前覆盖矩阵重建余域；复用多枢轴价格、严格所有权森林、容量 DP 及高底计数。 |

(19,222)、(19,276)、[(19,358)](../Research/Root19x358/Proof.md) 与 [(19,432)](../Research/JointFrontier2400/Agents/A/Proof.md) 已完整排除，移出待证计划。旧条件、撤回与发现日志保留为历史证据。

## 批量方法

优先构造同时覆盖多个精确键的联合赋值和丰度势证书；来源输入只能收取一次，输出重数可精确叠加。将 Euler 优惠作为全树唯一预算，允许匿名余块保留为合数；用完整实际指数分区与严格尾界验证每一状态。各层条件排除的数目不可相加作为完整覆盖。

历史计算分配及双枢轴证书见[详细计划](../Research/UnifiedEvening2400/NextPlan.md)，参见[方法覆盖](../Research/UnifiedEvening2400/MethodCoverage.md)。

## 证明工程与最终验收

1. 从完整 Git checkout 先运行 `python -I -S -B Research/Conserved2400/Verify.py --cold --independent`；随后按历史依赖运行 `Research/Root19x358/Check.py`、`Research/Root19x358/CheckProjection.py` 及历史入口的 `ledger negative`、`full19 full276` 组；保留历史提交原始字节。
2. 完成剩余 44 个精确键，确认全部 35 个开放分片余集为空。
3. 从冻结输入独立复验八根互素类、全部历史基线与新增算术证明；测量固定机器上的 72 小时端到端基准。
4. 依据[完整性审计](../Records/IntegrityAudit20261130.md)处理命名冲突，逐项核查证书、哈希及引用；保留已验收封包的原始字节。

[形式化研究问题](ResearchProblems2400.md) · [合并审阅](../Research/UnifiedEvening2400/MergeReview.md) · [历史计划（PR #16 冻结）](https://github.com/stormwhip/PerfectNumbers/blob/e9e164c2790cb203181592acf4382df5c959a789/Documentation/NextPlan2400.md)。
