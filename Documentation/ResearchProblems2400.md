# $10^{2400}$ 下界的形式化研究问题

令 $B=10^{2400}$，设 $N$ 为满足 $\sigma(N)=2N$ 且 $N\le B$ 的奇数。记规范根序为 $(19,7,11,31,13,3,5,17)$，$p$ 为其中首个整除 $N$ 的素数，$e=v_p(N)$。记 $H$ 为这八个素数中整除 $N$ 的集合。完整定义与已证引理见[总证明](Proof2400.md#1-覆盖规则)。

## 问题 1　穷尽现行前沿

**已知。** 八根互素类已排除。令 $A_s$ 为[逐片余集](../Research/AstraFinalAfternoon2400/OpenFrontier.json) 的 `ShardRemainders` 中分片 $s$ 的剩余指数集合。main 的 3,072 片中已有 **3,031** 片闭合，**41** 片满足 $A_s\ne\varnothing$；去重后有 **50** 个 $(p,e)$。

**求证。** 对每个上述 $(p,e)$，在规范根 $p$ 及 $p^e\parallel N$ 的条件下推出矛盾。整除型分片对 $e+1$ 的条件是 $d+1\mid e+1$，精确型要求 $e=d$。证明可以共享，但每个分片须覆盖其整个 $A_s$。

最新三个完整排除键见[证明索引](../Research/AstraFinalAfternoon2400/Proof.md)。条件结果及精确子域见[检查点](../Research/AstraFinalAfternoon2400/Checkpoint.md)和[活动账本](../Research/AstraFinalAfternoon2400/Results.json)。

## 问题 2　支持分割与拼接

**历史统计。** 在当时的 244 个实际指数上，SupportSplit 筛后余 6,556 个 $(p,e,H)$。合并晚间前已排除的完整指数、389 个条件证书及命中集 $\{3,5,17,19\}$ 后，[冻结支持位图](../Research/Session20261126/OpenSupport.json)余 3,259 个组合。再应用[990 的无五引理](../Research/Session20261126/NoFive990/Readme.md)，当时余 3,257 个。这些不是现行支持数。

**现行范围。** 对问题 1 的 50 个待证键研究支持分割。$(19,316)$ 与 $(7,28)$ 已由[夜间证书](../Research/Night2400/README.md)覆盖所有合法支持和分支，可用作拼接的复验实例。

**求证。** 对某个 $(p,e)$ 的每个剩余 $H$，在 $q\mid N$（$q\in H$）与 $q\nmid N$（$q\in S_8\setminus H$）下给出矛盾证书，其中 $S_8=\{19,7,11,31,13,3,5,17\}$。分支若取 $v_q(N)$ 的有限精确前缀，须覆盖所有相容指数及其完整尾段。

## 问题 3　可共享的尺寸与丰度证书

**已知。** 指标整除给出 $\sigma(p^d)\mid\sigma(p^e)$。多源证书可从不同精确素幂同时收取余因子重数，Euler 结构允许至多一处奇指数折扣。

**求证。** 对共享圆分因子的指数族，建立经整数复验的下界 $N>B$，或证明丰度 $I(N)$ 与 2 严格分离。每次提升须重核禁素、实际 $\sigma$-整除、重复计价及 Euler 位置。使用线性松弛时须覆盖未显式列出的素幂，证明无界列的约化成本非负，并向保守方向包围对数系数。

## 问题 4　来源赋值的整域覆盖

**已知。** 各精确素幂的 $\sigma$ 对根 $p$ 的赋值总和为 $e$。Euler 来源的已知、未知内部与外部素数分别有可核验的整数界。

**求证。** 对待证实际指数穷尽所有相容的 Euler 赋值窗口与普通来源。显式因子须认证素性和整除。未分解块以整数整除、试除下界或平方核证据处理，按互斥分支或不相交因子支持组合各项费用。

**根三专项。** 根三只余 6、12、856。对 856 的外部 Euler 一次幂，分别处理来源在 $A=\sigma(3^{856})$ 内、外两类，单独核算来源与余块的共享素数。指数 6 的首枢轴 1093 余 2、156、256，指数 12 的首枢轴 797161 余 1、96；见[现行精确子域](../Research/FinalNight2400/Report.md)。

**回归对照。** 1162 的[完整覆盖](../Research/Session20261126/Joint/Additional.md)与[旧候选审计](../Research/P3I00193Review/Readme.md)说明共用因子为何必须核账；1108 有[完整独立验收](../Research/Session20261126/Joint1108/Readme.md)。晚间完成的 [970](../Research/FinalSprint/Full970.md)、[990](../Research/FinalSprint/Proof990.md)也仅覆盖各自的精确指数，不能移用到 856。

**第三轮与过夜余域。** $(31,268)$ 须覆盖三高剩余及四高以上的全部指数；$(7,34)$ 的十个开放首纤维为 $1,4,6,10,16,18,22,24,28,30$；$(3,856)$ 的外部一次 Euler 短窗仍有 $(m,s)=(17,827)$；$(11,16)$ 须保留修正后未排除的外部 Euler 区间。见[理论计划](../Research/LiteratureBreakthrough2400/VerificationPlan.md)与[过夜总报告](../Research/AstraFinalAfternoon2400/Overnight2400/REPORT.md)。

## 问题 5　最终独立验收

完整证书须覆盖八根互素类及 3,072 个含根分片。独立验证器须从冻结输入重建分支、因子条件与终端不等式，并输出可重算的分片并集。72 小时评估另需给出固定机器、证书快照、峰值资源和恢复实测。

[任务顺序](NextPlan2400.md) · [发布验收](../Records/ValidationChecklist.md) · [早期研究纲领](https://github.com/stormwhip/PerfectNumbers/blob/9d74c34dda8908a19542b855c78ef2feb8844b66/Documentation/ResearchProblems2400.md)

联合模型的验收条件：未激活森林节点的丰度必须进入同一素数池；森林与 LP 的余块需求须按 $v_u(N)=\sum_vv_u(\sigma(v^{h_v}))$ 共同分配，未知余因子与 Euler 来源共享时须单独处理。[实验与明确缺口](../Research/P3I00193Review/Progress.md)。

历史 $(19,58)$ 的 C10 子域已由[完整键回执](../Research/FinalNight2400/Audit/TenReceipt.md)覆盖，不再列作待证问题。

**11 月 28 日接续域。** 最新接受域见[检查点](../Research/AstraFinalAfternoon2400/Checkpoint.md)。$(19,276)$ 首值 1、18 已由 PR #12 的新证明排除，仍余 2、8、16、28。PR #11 的[撤回候选](../Research/KimiFrontier/November28/Retraction.md)不作为依据。$(19,222)$ 剩余五个第三值及其他最新缺口见[下一步计划](NextPlan2400.md)。

## 问题 6　联合守恒与共享来源

**已知。** PR #13、#14 给出单位群同态、逐行丰度势、合并模数回边与共享乘子三次界，详见[第二轮理论](../Research/JointConservation2400/ResearchReport.md)及[独立审阅](../Research/JointConservation2400/MergeReview.md)。

**求证。** 对每个困难前缀构造覆盖全部可选素幂和尾部的逐行联合势，严格推出尺寸超支或守恒矛盾。根 31 的最后 102 前缀须保留低坐标内部及外部 Euler；根 19 的五前缀须覆盖剩余 19 供给；根三的平方余量需排除整个相容参数域。
