# 下一步计划

**3037/3072 闭合，35 片开放，43 个精确键，28 个单键开放片。** 状态为 `INCOMPLETE_FRONTIER`。[现行余集](../Research/DualKeyBreakthrough2400/OpenFrontier.json)应与[冻结前沿矩阵](../Research/JointFrontier2400/Shared/Frontier.json)及[本轮增量](../Research/DualKeyBreakthrough2400/Report.md)交叉使用。

## PR #22 接续任务

1. $(7,12)$ 的 59 个父前缀全开。优先拼接已获独立回执的 11 个子格，挑选余支最少的父前缀做全覆盖，再向整键推进。
2. $(31,268)$ 从 1/11 层精确余集继续，独立证明 1/10 解析核的覆盖；另立单轴、原点和 $\alpha=1$ 三个证明义务。
3. $(11,48)$ 从冻结输入重建 43+76 格，修复两项 floor 和四项辅助根/枢轴一致性问题，再重验作者报告的三个余格。
4. $(19,46)$ 继续处理 $q^6$ 的 45 格，并保存各首纤维的精确账本。$(19,30)$ 已独立核验 37/214，优先攻最小算术缺口。

[各子域范围和复验边界](../Research/FlashOvernight2400/MergeReview.md)。

## 冻结基线的优先级与方法

|优先级|对象|下一项证明义务|
|---:|---|---|
|1| (31,268) | **$\alpha\ge5$ 高双正**：78 → 58（V 已核）→ **43**（1/16，V 已签）→ **25**（1/12，V 已签：116142 窗、233744671 次试除、零亏）。**全 $\alpha$ 双正（含 $\alpha=1$）余 24346**（$q<10^{592}$ 下已排 2722/27068），二者是不同滤波器，不可相加；$(i,j)$ 投影余 24716，已包含单轴 369、原点 1。整键闭合即 **+1 闭片**。 |
|2| (7,12) | **单键片 P7_I00005**，闭合即 +1 闭片。$Q=16148168401$；$v_Q=12$ 或 42，$v_Q=42$ 下 $v_{173}=2,6,10$，终版独立回执：514 个完整父前缀已排 455，余 59（四组 7/29/3/20）；706 个子胜项不可与父项相加。 |
|3| (3,6)、(3,12) | $(3,6)$：B256/B156 高次已清，余一次 Euler 窗（$j\le197$、$j\le45$）与首值 2 三支；$(3,12)$：B 支被证尺寸/价格路线不可闭，A/C 仍需新质量引理。 |
|4| (19,30)、(19,46)、(31,2) | 逐首值全域排尽；(19,46) 只有三条首纤维之一被历史覆盖，(31,2) 962 个直接二级格联合排 380、余 582；部分森林仍需替代递推冷验。 |
|5| 批量方法 | 把 1/16、1/12 保留层推广到其它"两个匿名母块"键；把 OrderSlit/幂余因子 CRT 用到单块键的适配版本。 |

(19,222)、(19,276)、[(19,358)](../Research/Root19x358/Proof.md)、[(19,432)](../Research/JointFrontier2400/Agents/A/Proof.md)、[(7,486)](../Research/Conserved2400/C/CompleteProof.md)、[(7,906)](../Research/Conserved2400/A/Full.md) 与本轮 [(7,34)](../Research/DualKeyBreakthrough2400/A/Full734.md) 已完整排除，移出待证计划。

## 批量方法

同一余商 $H$ 的多种下界只能取 $\max$；来源输入只收一次，输出重数可精确叠加。EMIT-SQUARE 把"发射者高度"与"平方补齐"合为一个不等式，可直接移植到其它有 $R$-粗非平方块的键（配方见[迁移文档](../Research/DualKeyBreakthrough2400/Theory/Transfer.md)，注意单块键只有 $n_{\rm ns}\le1$ 个 $R$、$h=c$ 必须单独枚举）。1/20 → 1/16 → 1/12 的母块保留层已在 $(31,268)$ 上给出可验证的定量增益（78→58→43→25），是下一步最值得推广的算子。

历史计算分配及双枢轴证书见[详细计划](../Research/UnifiedEvening2400/NextPlan.md)，参见[方法覆盖](../Research/UnifiedEvening2400/MethodCoverage.md)。

## 证明工程与最终验收

1. 从完整 Git checkout 先运行 `python -I -S -B Research/Conserved2400/Verify.py --cold --independent`；再运行 `python -I -S -B Research/DualKeyBreakthrough2400/Verify.py --full`；随后按历史依赖运行 `Research/Root19x358/Check.py`、`Research/Root19x358/CheckProjection.py` 及历史入口的 `ledger negative`、`full19 full276` 组；保留历史提交原始字节。
2. 完成剩余 43 个精确键，确认全部 35 个开放分片余集为空。
3. 从冻结输入独立复验八根互素类、全部历史基线与新增算术证明；测量固定机器上的 72 小时端到端基准。
4. 依据[完整性审计](../Records/IntegrityAudit20261130.md)处理命名冲突，逐项核查证书、哈希及引用；保留已验收封包的原始字节。

[形式化研究问题](ResearchProblems2400.md) · [合并审阅](../Research/UnifiedEvening2400/MergeReview.md) · [历史计划（PR #16 冻结）](https://github.com/stormwhip/PerfectNumbers/blob/e9e164c2790cb203181592acf4382df5c959a789/Documentation/NextPlan2400.md)。
