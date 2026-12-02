# 2026-12-02 条件域证书

冻结基线 [`b432094fc9f9811f2a35c4e36bad1884f19ba519`](https://github.com/stormwhip/PerfectNumbers/commit/b432094fc9f9811f2a35c4e36bad1884f19ba519)。本封包是研究增量，不更改正式前沿，不声称证明 $N>10^{2400}$ 或关闭规范片 `P7_I00005`。新增 92 个完整首纤维；条件格、父前缀和单轴不混入此数。见[可复用证明流程与续算顺序](ReusableProofSearch.md)。

## 规范键 `(7,12)`：离线搜索封包

另见 [粗块与新森林封包](RoughBlocks3016/Proof.md)：它在离线封包外严格排除十格，完整封掉 `42,10,30`、`42,10,46`、`42,10,60`、`42,2,60`、`42,2,96` 五个父前缀。与离线封包合计将原已展开余格由 116 再减至 106；[两个旧展开完整父证书](SevenDomains/Old42Proof.md)与[合并冷验](SevenDomains/Old58Proof.md)再排 `42,2,42`、`42,2,58` 的四个活格，余 102；[三项新整父](SevenDomains/OldMoreProof.md)与[整父 `42,2,52`](SevenDomains/Old52Proof.md)再将旧开放格减至 91；[整父 `42,2,70`](SevenDomains/Old702Proof.md)再排三格，余 88；[三个整父与一个独立旧格](SevenDomains/Old36And5216Proof.md)再排六格，余 82；[整父 `42,10,42`](SevenDomains/Old4210Proof.md)再排两格，余 **80**。[分裂域封包](SevenDomains/Proof.md)为此前 22 个未展开父前缀重建完整精确域，生成 1,069 个待证义务；其中由[十五批精确森林](SevenDomains/MoreForests.md)及[完整 `42,2,66` 父证书](SevenDomains/Parent66Proof.md)以及[完整 `42,2,72` 父证书](SevenDomains/Parent72Proof.md)及[完整 `42,2,24` 父证书](SevenDomains/Parent24Proof.md)、[完整 `42,2,40` 父证书](SevenDomains/Parent40Proof.md)严格排除 317 格；[后续互斥证书](SevenDomains/FollowingNullsProof.md)再排 41 格，同一域累计排 **358** 格、余 **711**（650 普通、61 Euler）。加上旧展开区，相对公开记录共新增 **21 个整父**，不是完整规范键。

[冻结余集](../GeminiMorning2400/Key7x12/Residual4.json) 有 154 个展开格与 22 个未展开父前缀。公开 [Gemini 修订回放](../GeminiAppRevision20261201/IndependentReview.md)排除其中两格。离线搜索有 31 份直接森林证书，其中一格和公开修订重复；结构分裂和迁移又给出 6 格（5 份分裂、1 份直接森林）。去重后本封包提交 **36 个相对已公开证书新增的条件格**，其中 `42,10,66` 是相对公开记录新完成的父前缀。与公开证书合取后，余 **116 个展开格（30 个父前缀）和 22 个未展开父前缀**。

以下回执只对应离线搜索封包，未把另纸粗度证明重复计入。

[证书](SevenCertificates.json.gz) · [精确覆盖表](SevenCoverage.json) · [复验入口](VerifySeven.py)

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifySeven.py
```

验算器重建每个精确前缀，核查素性、禁素、森林结构、分裂的指数全集及尾段，重放公开的两格并重算余集。每个森林使用独立整数递推与冻结 `Compose.Forest`，严格要求证明叶的未取整下界 $>10^{2400}$。不加载模型也不依赖其分数。本核验依赖冻结的历史父前缀与历史余集；不声称重新核验了全仓库历史。程序拒绝 `python -O`，对使用的 Pocklington 因子表检查因子底互异且累计乘积整除 $n-1$。

## 规范键 `(31,268)`：条件 Euler 截断

[双向 CRT 证明](ThirtyOneProof.md)利用同一个分解等式在两侧择较便宜的变量枚举，将冻结上界从 `10^586` 压至 `10^584`；再以[解析返流和逐来源平方核](ThirtyOne583Proof.md)推进至 `10^583`，随后由[圆分小因子排除](Scaled31Proof.md)推进至 `8·10^582`，再由[逐商 Hensel 与异构 CRT 合并](Scaled31Factor4Proof.md)推进至 `4·10^582`，再以[完全复验的 25 窗](Scaled31Factor2Proof.md)推进至 `2·10^582`，再以[26 个完整窗口](Scaled31Factor1Proof.md)推进至 `10^582`，继而经[重新复验的 26 窗](Scaled31Factor08Proof.md)推进至 `8·10^581`，再经[分桶 CRT 和单商圆分](Scaled31Factor05Proof.md)推进至 `5·10^581`，以[重新配置的 27 窗](Scaled31Factor03Proof.md)推进至 `3·10^581`，再由[双缓存 CRT 与紧凑复验](Scaled31Factor02Proof.md)推进至 `2·10^581`，再由[缓存 Hensel 与 27 窗双冷回执](Scaled31Factor013Proof.md)推进至 **`13·10^580`**。在冻结 `10^583` 网格设置下，双正开放格从 24,147 降至 24,047。`584` 级有[独立复验](VerifyThirtyOne.py)及[回执](ThirtyOneCoverage.json)，`583` 级有[独立复验](VerifyThirtyOne583.py)及[回执](ThirtyOne583Coverage.json)。[互斥加宽窗口](WideGridProof.md)另排 66 个双正格，联合余 23,981，再由[新阈值的两带 51 个窗口](NarrowWideGrid31Proof.md)降至 23,930，[第四带](NarrowWideGrid31Fourth.json)再降至 23,920，[第五带](NarrowWideGrid31Fifth.json)后余 23,911，再由[第六带](NarrowWideGrid31Sixth.json)降至 23,896，[第七带](NarrowWideGrid31Seventh.json)后余 23,887，再由[第八带](NarrowWideGrid31Eighth.json)降至 **23,881**。另有[精确 1/8 费用](Reserve8Proof.md)，双正的高 Euler 指数余格由 9 降至 4，[独立封掉唯一九次位置](VerifyReserve8Nine.py)及[三个五次位置](Reserve8FiveProof.md)后，双正高指数余域为 **0**，不混入线性网格。[两轴的九次及以上精确回流穷举](AxisNineProof.md)亦全部排除，故整个键只可能取 **`α∈{1,5}`**；五次层在两单轴也已全部关闭，仅原点可取五次；线性层未关闭。原点另用[强制供给价格](OriginProof.md)与 [`q=29` 丰度禁素](Origin29Proof.md)，经[复验组合](OriginCapProof.md)把统一指数上限从 85 降至 61，再用[真发射素数的净费及大底截断](Origin61Proof.md)排除整层 61、57、53、49、45、41，降至 37，再由[两层独立输出账本](Origin37Proof.md)排除全部 61 个候选底，降至 33；[再排完整 33 和 29 层](Origin33And29Proof.md)，再以[精确零回流和 1,265 个素根付款](Origin25Proof.md)封掉 25 层，再以[零回流与双向真实回流账本](Origin21And17Proof.md)排掉 21、17，并以[八分之一储备、近 Euler 净费及递归出边](Origin13Proof.md)排掉 13；[全量 CRT 回流与素因子账本](Origin09Proof.md)复验 42,589 个底并排掉 9，原点上限现为 **5**；该五次层已排除 `q≤10^7`，且双零真实回流类已排除 `q>10^8`。

## 规范键 `(11,6)`：完整首赋值纤维

[根十一证书](../Key11x6/Proof.md)和[第二阶段证书](../Key11x6/Stage2/Index.md)完整排除 `v_45319(N)∈{28,30,32,36,40,42,46,52,58,70,72,82,88,100,102,108,112,126,136,150,156,162}`，总完整首纤维由 57/98 增至 **79/98**。[150 的单包冷验](../Key11x6/Stage2/F150DeliveryPlan.md)覆盖整条首纤维，而非只覆盖无 3 子域。

## 大根方法复用到其他规范键

[跨键首纤维证书](../CrossKeys2400/Proof.md)将 `(11,16)` 的已排首纤维从 29/47 增至 34/47（`f=52,60` 已改用[独立全阶 Euler 证明](../CrossKeys2400/PriceAudit.md)），`(11,18)` 从 16/37 增至 [33/37](../CrossKeys2400/Proof.md)，`(13,4)` 从 28/122 增至 39/122，`(11,4)` 从 42/211 增至 78/211。这些是各键首赋值纤维，而非规范键本身；`(11,16)` 的 `f=60` 补齐已修正 v2 路线未覆盖的 `α=1, i≥36`，不复用撤回的 v1。

## 规范键 `(19,30)` 与 `(19,46)`：三个不混算的域

[根十九封包](NineteenDomains/Proof.md)及[森林增长补包](NineteenDomains/GrowthProof.md)将 `(19,30)` 的精确余格从 177 降至 **142**，将 `(19,46)` 的 `v_q=6` 双赋值余格从 45 降至 **0**，[完整首纤维证明](NineteenDomains/Q6FinalProof.md)从冻结投影独立重放 238 格；另用[发射素幂的指数间隙](NineteenDomains/PowerProof.md)与[粗度反馈](NineteenDomains/JointProof.md)，将同键 `v_q=12` 的外置线性 Euler 层由 222 降至 207，再经[万亿级粗度复验](NineteenDomains/Q12PrimeExtensionProof.md)及[随乘数收紧的精确窗口](NineteenDomains/Q12ShiftedProof.md)降至 204，再由[互素乘数加价](NineteenDomains/Q12MassProof.md)降至 200，并以[精确分段筛扩展](NineteenDomains/Q12MassExtendedProof.md)降至 197，再由[扩大粗度及两类整根](NineteenDomains/Q12PaidRoughBeyond.md)降至 **195**（完整排除 `j=10,a=14,…,40`）；其中[外置普通发射源的子域](NineteenDomains/Q12ExteriorPaid33Proof.md)另从 77 降至 72，并由[含重叠付款的更强外源证明](NineteenDomains/Q12ExteriorOverlapProof.md)降至 67，再由[因子成本预筛和完整根重验](NineteenDomains/Q12OutsidePrescreenProof.md)降至 **66**，不计入全层排除。另对 `v_q=10` [无条件排除 381/1,534 个精确格](NineteenDomains/Q10Proof.md)，再[独立排除 88 格](NineteenDomains/Q10EighteenProof.md)，合计 469 格、余 **1,065**，其中完整闭合三个二级赋值 `v_{A10}=14,18,20`；不把 `α≥5` 表重复计入。`v_q=10,12` 仍有余域，不更改规范键计数。

## 学习排序对照结论

[三轮组外对照](LearningStudy.md)均未验证出等 CPU 预算下的新闭格增益。成本感知 Ridge 在固定 16 次子 DP 回放中与大根启发式各重现三个既有闭格（85.9 对 99.3 核秒），但更换标签后未保留该优势，且这不是独立前沿的在线结果。本次新增闭合与截断不依赖机器学习；模型排序不作为默认搜索策略。
