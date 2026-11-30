# 下一步计划

**3034/3072 闭合，38 片开放，47 个精确键，30 个单键开放片。** 状态为 `INCOMPLETE_FRONTIER`。派工以[主线余集](../Research/Root19x358/OpenFrontier.json)与[逐键覆盖矩阵](../Research/UnifiedEvening2400/MethodCoverage.md)为准。

## 当前优先级

|优先级|对象|下一项证明义务|
|---:|---|---|
|1| (19,432) | 处理余下 5+7 个精确深前缀，逐项检查所有 Euler 角色。 |
|2| (31,268) | 承接至少五个普通高底、无 3 至少 17 个的条件结果；继续完整分类匿名来源及共享返流。 |
|3| (3,856) | E3 一次 Euler 内外来源共同排除 680–723 深度；继续内源 724–856、外源 732–856 的精确余域，其余 Euler 角色另行覆盖。 |
|4| (7,34)、(7,12)、(31,2) 与低指数族 | 从当前覆盖矩阵重建余域；复用多枢轴价格、严格所有权森林、容量 DP 及高底计数。 |

(19,222)、(19,276) 与 [(19,358)](../Research/Root19x358/Proof.md) 已完整排除，移出待证计划。旧条件、撤回与发现日志保留为历史证据。

## 批量方法

优先构造同时覆盖多个精确键的联合赋值和丰度势证书；来源输入只能收取一次，输出重数可精确叠加。将 Euler 优惠作为全树唯一预算，允许匿名余块保留为合数；用完整实际指数分区与严格尾界验证每一状态。各层条件排除的数目不可相加作为完整覆盖。

历史计算分配及双枢轴证书见[详细计划](../Research/UnifiedEvening2400/NextPlan.md)，参见[方法覆盖](../Research/UnifiedEvening2400/MethodCoverage.md)。

## 证明工程与最终验收

1. 从完整 Git checkout 运行 `Research/Root19x358/Check.py`、`Research/Root19x358/CheckProjection.py` 及历史入口的 `ledger negative`、`full19 full276` 组；保留历史提交原始字节。
2. 完成剩余 47 个精确键，确认全部 38 个开放分片余集为空。
3. 从冻结输入独立复验八根互素类、全部历史基线与新增算术证明；测量固定机器上的 72 小时端到端基准。
4. 依据[完整性审计](../Records/IntegrityAudit20261130.md)处理命名冲突，逐项核查证书、哈希及引用；保留已验收封包的原始字节。

[形式化研究问题](ResearchProblems2400.md) · [合并审阅](../Research/UnifiedEvening2400/MergeReview.md) · [历史计划（PR #16 冻结）](https://github.com/stormwhip/PerfectNumbers/blob/e9e164c2790cb203181592acf4382df5c959a789/Documentation/NextPlan2400.md)。
