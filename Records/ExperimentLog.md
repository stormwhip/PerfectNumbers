> **仓库精简记录（2026-11-22）**：主目标统一为 \(N>10^{2400}\)，过时的 V1–V15/V17 源代码、旧 CI 工作流与实验性脚本已从当前主分支删除。历史运行日志仍在本文及 Actions 中，全部旧文件可从 [精简前原始快照](https://github.com/stormwhip/PerfectNumbers/tree/124ab21449d4afd9d017a32faa9bd27253943c70) 恢复。当前入口为 [CurrentStatus2400](../Documentation/CurrentStatus2400.md)、冻结 V21 的 ProofTreeV21.cpp 与实验性独立验证器 V2。

# Experiment Log

## 2026-12-01 PR #23 合并

合并提交 `78de878afb0e662e209ad4ee141e65278a42f50e`。PR #23 已合并；研究前沿为 3037/3072 闭合、35 开放片、42 候选剩余键、29 单键片、45 关联。$(11,48)$ 的独立全键重放尚未结束；验收前正式已核键余数为 43。$(7,12)$、$(31,268)$ 与理论试验的分套复验已通过，分片账本独立重算通过。旧 CI 的唯一结构错误为工作流文件名，已改为 PascalCase，待新检查确认。 14 个冻结文本文件恢复 CRLF 后匹配原 SHA-256；原清单未改，二进制仍严格验证。合并按用户指示先完成，待全键复验后正式验收。[Actions](https://github.com/stormwhip/PerfectNumbers/actions/runs/46538364187)。

This log separates **imported historical claims**, **directly observed experiments**, and **proof-checked results**. Dates use YYYY-MM-DD.

## 2026-11-30 PR #21 合并审阅

审阅原始 head `3a3baa970f4a0f72a26da30c950dc414e23282ee`，整理后 head `d222b280985888e3c1fd2260572b48399f628b99`，合并 `9635b7d9c975ac328dd2dc795d665880d97379f0`。看板 CI 通过。审阅独立重算冻结与新账本双向关联：仅移除 P7_I00002、P7_I00003 上的 (7,34)，无新增闭片，3037/3072 闭、35 开、43 键、28 单键片、46 边。独立重算第三格集合差：1253→1175→827→655，后续 79+51+403+18+84+8+4+3+4+1 个第三格证书互不相交且穷尽，终余表 40 行全部为空；第四指数任务不计入第三格数。算术验收沿用提交的 V 回执，本次审阅未独立执行重型算术或全历史冷重放。修复统一入口 `--full` 传递及保留层复验调度，统一文档、报告、实验日志和看板终版数据；保留冻结证明证书。

## 2026-11-30 双键攻坚轮（研究分支，PR #21）

冻结基线 `32fec6a0cdc70ac96ed735ed4d9f33f792b2554b`。[PR #21](https://github.com/stormwhip/PerfectNumbers/pull/21) 从该 SHA 独立重建余集（3037 闭、35 开、44 键、27 单键片、48 关联，与冻结基线逐边相同），随后**新增完整键 1 个：$(7,34)$；新增闭片 0**；登记后 3037 闭、35 开、**43 键、28 单键片、46 关联**。

* **(7,34) 完整排除（`PROVED_FULL_KEY`）**：41 个真二级行共 1253 个第三真格，逐批排尽（78 单层 + 348 森林 + 172 增强 + 79 第三森林 + 51 Graft1 + 18 Split1 + 84 Split2 + 403 Graft2 + 4 Nested1 + 8 Split3 + 8 Four1/2/3；Four2/3 的 93 个第四指数任务单列），40 行 $j=\varnothing$，$v_T=1$ 整首排尽。V 独立复算 1253/1253（0 遗漏、0 重复）。两片与他人共享，故 0 新闭片。
* **(31,268)**：**$\alpha\ge5$ 高双正** 78 → **58**（V 已核）→ **43**（1/16，V 已签）→ **25**（1/12，V 已签）；**全 $\alpha$ 双正（含 $\alpha=1$）**在 $q<10^{592}$ 下排 **2722/27068**，余 **24346**——这与上面的高次层是**不同滤波器，不可相加**；高次单轴 30 → 27 → 20。
* **Euler 截断**：EMIT-SQUARE 给 $q<10^{602}$（$R=10^8$）、$10^{599}$、$10^{598}$；COFACTOR-POWER 与 JOINED-CUT 再压到 $10^{595}$、$10^{593}$、$10^{592}$。六档全部由 V 以不同算法复核。
* **通用引理**：Euler 返流—平方补齐联合余商（44 键扫描 27 键 floor 提高、0 闭键）、Euler 行移出供给账本、第三真轴完整性、单所有者森林、$R$-粗分段筛到 $10^{11}$，及迁移配方 P0–P7。
* 失败与边界：$(3,12)$ 两首值余域精确重建但未闭，且 B 支被证"尺寸/价格路线原理上不可闭合"；$(19,30)$ 214 格只排 4，$(19,46)$ 仅一条首纤维被覆盖，$(31,2)$ 962 直接二级格联合排 380、余 582（部分森林待替代递推冷验），$(3,6)$ 五支仅清高次层；$(31,268)$ 原点 $(0,0)$ 与小原点 $q$ 在现有引理下不可判。

[总报告](../Research/DualKeyBreakthrough2400/Report.md) · [证明与引理](../Research/DualKeyBreakthrough2400/Proof.md) · [独立核验](../Research/DualKeyBreakthrough2400/V/Audit.md) · [新账本](../Research/DualKeyBreakthrough2400/OpenFrontier.json) · [余域](../Research/DualKeyBreakthrough2400/Frontier.json)。`Dashboard/Build.py` 本地重建输出 3037/3072、35 开、43 键、28 单键片。

## 2026-11-30 PR #20 合并审阅

冻结基线 `144dad248cf17788bc013cd6beff6b123790b1ba`；审阅 head `56f66fa7b34de9495ebad0f98ae898c42df8e94c`；合并 `9ad6c0fc9dff9b5fcd8c1c4e197216d1afd9a171`。独立重算集合差及两个方向的映射：仅清空 P7_I00092、P7_I00154，3037 闭、35 开、44 键、27 单键片、48 关联。逐根开放数 3/0/10/4/5/0/9/4（根序 3/5/7/11/13/17/19/31）。审阅两条整键证明摘要、编排入口及 V 回执；[看板 CI](https://github.com/stormwhip/PerfectNumbers/actions/runs/46395769707)通过。重型算术采用提交内的分段复验记录，本次合并审阅未重新执行全部算术。未改变冻结证书字节。[证据](../Research/Conserved2400/V/Audit.md) · [现行余集](../Research/Conserved2400/OpenFrontier.json)。

## 2026-11-29 PR #17 合并审阅

冻结基线 `e9e164c2`；审阅 `b8323b31`；合并 `dbecf654`。独立集合差核验两个单键片、39 个开放片、48 个不同键、31 个单键片、52 个片键关联；374 个末端回执标识唯一。审阅核心验证器及已提交冷重放日志；本次未重跑完整算术，GitHub 未返回 PR head 的 CI 状态。保留历史原始字节与证书路径。[合并审阅](../Research/UnifiedEvening2400/MergeReview.md) · [主线余集](../Research/UnifiedEvening2400/OpenFrontier.json)。

## 2026-11-28 PR #13、#14 理论审阅

两轮纯理论提交已依序合并。独立任意精度整数复算根 19 五前缀的 15 个余数、赋值、单位及 2677 条件下界；核查根 31 两块互素性、模 8、旧零坐标外位尺寸比较及根 31、7 的末端阈值。订正旧摘要关于 102 外部高次 Euler 的过宽结论。未运行历史验证器或搜索实验。无新增完整键、闭片，3031/3072 保持不变。[审阅](../Research/JointConservation2400/MergeReview.md)。

## 2026-11-28 PR #10 研究分支复核

冻结审阅对象 `882e341b`，基线 `1447d41b`。直接读取基线正反映射（Git blob `de821605b9bb0c124ff8ca4a576f85ced96afaa2` 与 `efad9522397f1b9a79aaf27c4ab90e65d58d1683`）、最终 Results.json、OpenFrontier.json 和 Proof.md，用独立集合差重算所有余集，逐项验证 25 个完整记录唯一、归属一对一、正反映射一致、未删除其他成员；最终 3029 闭、43 开、53 键、35 单键片。最终账本 102 行，其中 25 完整、77 条件；旧 93 行是早期冻结检查点。本次只直接执行账本与映射核验；逐键算术及五项历史回归引用原 PR 的冷重放回执，未重新运行全部算术。 [逐键回执](../Research/FinalNight2400/Proof.md) · [验证边界](../Research/FinalNight2400/Validation.md) · [PR #10](https://github.com/stormwhip/PerfectNumbers/pull/10)。

## 2026-11-27 Gemini 增量审阅

冻结主线 `2d39840d`；原始三件提交逐字节保存。复跑 16 个素性证书及五个算术入口；数学审阅补齐 $(19,618)$ 的 26 个高偶枢轴赋值的高次 Euler 域，重新枚举 91 个活赋值。$(13,508)$ 与历史 45/46 的已验收证书求并，新增完整键 1、闭片 1；现行 3,004 闭、68 开、78 键。接受 $(7,438)$ 与 $(19,618)$ 两组条件证书，另两组候选不计覆盖。 [审阅与复验](../Research/GeminiFrontier/Review.md) · [账本](../Research/GeminiFrontier/Delta.json)。

## 2026-11-27 夜间增量

基线 `49b19bbd`。根 7、13、19 分别排除 7、1、5 个不同的 $(p,e)$，各自清空对应的单指数分片。累计 3,003 闭、69 开，余 79 个待证键。[逐片余集](../Research/Night2400/ShardToKeys.json) · [证书与冷复验](../Research/Night2400/README.md) · [PR #8](https://github.com/stormwhip/PerfectNumbers/pull/8)。

## 2026-11-26 晚间：18 个完整指数，16 个新增闭片

以 `2b53c830` 的 98 个开放分片、110 个实际指数为输入。逐包验收后按整片投影，得到 2,990 闭、82 开、92 个开放实际指数。规范根 3 的 970 与 990 均覆盖全部来源分支；根 7 的 90 和 168 虽被排除，`P7_I00005` 仍需排除指数 12。五个新增全局命中集及 23 个低根三枢轴分支不计入闭片数。[逐包摘要与哈希](../Research/FinalSprint/Delta.json) · [证明与复验](../Research/FinalSprint/Proof.md) · [PR #7](https://github.com/stormwhip/PerfectNumbers/pull/7)。

## 2026-11-26 森林前缀深化

基线 `2889e47f`，因子候选来自 data-v1（SHA-256 `ff1e84b119949ffcce57b29616d57ed5d03793ad3e4f74f1b203ad0e809f4119`）及精确分圆余项。244 个指数的首轮搜寻取每种奇偶模式 36 个合法精确指数；超过候选下界 1600 的分支扩大到 128 项，以薄弱模式的真实几何和重新选择子节点。全域第一次扫描只有 (3,46) 的浮点分数超过 2400。经深化后 11 个不同种子获两套整数复验；其它搜寻结果不作为排除证据。[逐包 SHA-256、整数下界和剩余清单](../Research/Session20261126/Delta.json)。

### 第二阶段：精确枢轴、联合供给与独立复验

固定主线的午间全账本已重放，返回 `PASS 267 actuals; 202 new shards; 204 remain`（本机原始日志 SHA-256 `05f1a3494495aa2e7761e7ff6a35ef2be1c71ecda18c3598a7cdc73fb50952ba`）；八根互素类另重放，8,897 个选项、12,455 行、8,616 条因子关系，下界 `4183.209493`。这不是声称所有历史 3,072 个任务都重新计算完毕。

在初始森林之上扩大至 256/384/512 个合法前缀选项，用弱叶的圆分余项寻找因子，并按实际来源重新分配子树归属。公共数据库与 ECM 的输出只作提示，节点最终重验素性、因子及 Euler 位置；误入候选的标签 2 被正式验证器拒绝，移除后重新搜索。若普通树仍不足，则穷尽一个或多个强制素数的精确幂，每个幸存子域单独生成森林。供给森林使用同一指数选择的赋值与尺寸联合下界。第三级检查点：74 个完整证明包有重复，独立冷回放并集为 **64** 个不同实际指数、**47** 个新增完整分片。另有 389 个条件支持证书，与三个新全局命中定理分开登记。

失败对照：仅给原普通森林附加单个丰度乘子，在测试的 116 个候选上未产生新过线；这是对该次松弛和价格网格的实验结果，不是对丰度路线的否定。对若干困难的固定枢轴分支只用 1,201 以下素数、普通前缀 24 的终端松弛，测试值包括 (3,78) 的 789 与 (13,640) 的 2021，均未过线。单靠增加不活跃标签或成功因子分解不能作为证明。

### 完整闭合 1162 与第四检查点

主线旧候选缺少对来源重合和未激活森林节点丰度的正确计价。修补后独立实跑 [全验收](../Research/Session20261126/JointReplay.py)：筛后 208445632 个候选、外/内来源各 42 叶，均通过。双枢轴覆盖、多态供给树、两种有理共享价格森林与完整根三支持树分别按贡献键合并，104 个已验包净排除 88 键、闭合 68 个原开放分片（2936/3072）。原 6556 个支持子域中，完整键覆盖 1775 个，条件与全局证明覆盖 413 个，重合 122，故剩 4490 个子域、156 个实际指数。该统计属于提交 `df1832eb`。先前 1162 的候选数值不能单独用于任何一项排除。

补充的失败路线：对 13 个初始无已识别根因子、指标为素数的几何和，筛尽 $q=2kh+1$ 的 $0\le k\le180000000$，未发现新因子。该试验不代表这些数的素性，更不能排除其余大因子或相应实际指数。对 31 的指数 388，固定其强制因子指数 18 的分支仍可能有未分解的 459 位余块；裸几何和尺寸界不足。相关非完备分支在验收器中保持开放。

### 第一百个净排除键

第五个检查点使用 124 份完整排除证书；重新投影至冻结的 244 个键，净排除 100 个，清空 78 片，尚有 126 片、144 个实际指数。按规范根 19、7、11、31、13、3，净排数依次为 20、19、17、4、13、27。新增的精确树不依赖浮点下界：例如根三指数 60 的 48 个穷尽分叉有 1,021 个整数森林叶；根七指数 462 的 2 个分叉有 77 个森林叶。固定赋值的递归供给包则在每个新状态重算输入预算。完整键的支持投影覆盖 2,135 项，与 413 个条件及全局排除重合 148 项，因此此时还剩 4,156 个支持组合。上述交并可用 [SupportProjection.py](../Research/Session20261126/SupportProjection.py) 重建。

### 第六检查点：混合精确树与可移植性

136 份完整证明的并集为 109 个实际指数及 87 个新增闭片。根三指数 16 的混合树有 688 个纯整数森林叶、20 个分叉、720 个直接矛盾以及 1 个严格终端对偶叶；对偶叶所固定的全部素幂必须与当前树路径一致。根 11 指数 598 的供给递归证书有 7,420 个状态，含 455 个分叉。根三 1162 的 50 个见证文件按仓库命名规范重命名后重新运行了完整 Python 分支和 C++ 独立筛，得到相同数学结果。辅助部分证明均单列，不为 1108、990、970、856 记整指数。本检查点 117 片、135 个实际指数、3,956 个条件支持组合仍开放。

### 1108 完整分量验收

相对前一期，加入 $(11,210),(11,522),(3,1108)$ 后净计 112 个不同实际指数，剩 114 片、132 键。1108 的最后一项外来源净下界必须配 $10^{2122}$，仅用旧的 $10^{2120}$ 不足。实测 5,469,575 个低前缀位置和 2,909 次条件素数阶检验；内侧 42、外侧 40+1+1 叶均通过，另编译运行覆盖 $10,175,119,360,001$ 的范围验证器。所有在 [Proof.zip](../Research/Session20261126/Joint1108/Proof.zip) 中与逐组件冷验相交的程序、证据数据均按字节比对。初代容量实验把后识别的大素数遗漏在部分匿名项中，未入账；最终模型执行全局剥离并重新生成所有受影响对偶。独立的 83/84 或只给一个最弱叶的演示不构成完整验收。

### 118 键与源平方终端

新增入账的 $(7,432),(13,26),(7,660),(11,420),(19,106),(7,862)$ 经单包严格整数重放，并与 112 键检查点求并。最后一项必须审计 $t^{30}$ 的[特殊来源平方叶](../Research/Session20261126/SourceSquare862.md)及同包其余 12,875 状态；$(13,26)$ 与别的键共用分片，不能凭这个键单独闭片。当前 145 个完整证明包覆盖 118 个键、95 个新增分片。原 6556 个支持条件中的 2570 项被完整键覆盖，413 项由支撑排除，其中 186 项重合，余 3759。对匿名范围筛或共享 H 的部分预算没有重复计数。

### 121 键：根三 18 与根十三 568

紧凑根三 18 包在首个强制素数 363889 的全部 104 个预算可行实际指数上重建 1448 个森林叶、28 个穷尽节点、1496 个直接矛盾，标准树验证器完整冷验通过。13×568 的 2404 状态树在六个精确终端对 11 个不同未知块做确定性受价素数全范围检查；本机 0.9.0 版 python-flint 的独立全规模收费核验约 996.49 秒，快模式的整数显式乘积仅作对照，不能替代全模式。连同仅余 6 个非直接枢轴叶的 7×148，完整并集净排除 121 个实际指数、闭合 98 个原开放分片；剩 106 片、123 实际指数。完整证书包含 C++17 和（仅 13×568 所需）公开精确模多项式依赖[说明](../Research/Session20261126/Anon568/Readme.md)。

### 一百个新增完整分片

根十九的 38、56 在 109/60 个森林叶的全域树中分别完成。两项虽为完整实际指数，但仍有共享同一分片的其它指数未排除；不能把两份包直接加为两个闭片。19×408 的一个新确定素因子将原来的长搜索缩成 51 个状态，7×838 的确切分解与树复验则用了 5330 个状态。相对初始 204 个开片，至此新增清空 100 个；152 份包净排除 125 个实际指数。未闭集合与其逐指数因素见[完整诊断表](../Research/Session20261126/OpenFrontier.tsv)。

### 百片以内的开放账本

19×22、19×24、19×54、19×60 完成标准双整数树冷验，首层指数预算、次级因子链和尾部均覆盖。3×22 用独立重建的全部56个主枢轴指数合并，验证938个森林叶、21个分支和970个即时矛盾。3×10 用修订版的全部85个主指数，独立验证3608个森林叶、145个分支、3844个直接矛盾；GMP 加速仅替代精确模运算与整数乘积，不替代素性链或接受浮点评分。7×658 的3902状态另经全域供给递归冷验。以上更新后共159份完整证明，净132个实际指数，闭合105个原开放分片；同一指数重复在多个旧分片时按全集投影，不据文件名计分。

### 截收核验：根十九小指数、根三低指数与修正回归

19×26 包有 186 个森林叶、2 个分裂节点、189 个立即矛盾，所有 6486 个标签均进入素性核验。19×490 的一次候选验证曾在固定素数几何和的余因子枚举处保守拒绝，未以旧失败版本入账。改为精确枚举最多33个余因子（不是假定无解），唯一受影响路径实际有21个，逐项不整除；森林外部费用的旧限额不变。[具体余数、步长与上界](../Research/Session20261126/SupplyForest/Recursive/Cofactor490.txt)。更正后的完整树重建 12870 状态：816 分裂、10205 质量、593 固定 Euler、1256 联合，深度15。根三指数 6 和 12 的额外 232 个条件分支不计入实际指数或分片数；完整低根树和条件包分开登记。

截收全量 161 份完整证明，净134键、106片。可比口径的支撑投影余3259；另用 $(3,990)$ 的无五定理去掉确切两项 $H=\{3\},\{3,17\}$ 后余3257，仍只按110个未解实际指数、98个开放分片记账。详细的逐根进展、方法重合、未解指数及下一阶段条件见[本轮报告](../Research/Session20261126/Report.md)。

## 2026-11-25 根 3 指数 1162 候选审计

- 原包标准库重放 39.11 s：166 个素性证书、1,276 个显式辅助素数及 42 个叶节点通过，程序报告 2400.93。
- 扩大 Euler 来源枚举后 1,276 个显式辅助素数通过（20.27 s）；删除单重数净成本优惠后，最弱叶重算为 2399.9768082683。结果尚未获数学验收，新增指数和分片均为 0。[审计及输入摘要](../Research/P3I00193Review/Readme.md)。

## 2026-11-25 支持分割与仓库整理

- 基线提交：[`9d74c34d`](https://github.com/stormwhip/PerfectNumbers/commit/9d74c34dda8908a19542b855c78ef2feb8844b66)。冻结账本 Git blob 为 `3a7b6812aafed3dddd228c34ed9575324d242887`。
- 用 `python3 -I -S -B Research/SupportSplit/Verify.py` 从固定提交的程序和账本复验。结果为 11,398 个组合、4,833 个基础排除、9 个新增条件排除、6,556 个开放组合，完整实际指数新增为 0。[证据表与命令](../Research/SupportSplit/Readme.md)。
- 主证明合并支持分割推导，版本进度表索引各批冻结账本。上午批次的候选排序见[历史快照](https://github.com/stormwhip/PerfectNumbers/blob/9d74c34dda8908a19542b855c78ef2feb8844b66/Research/Nov25/Forecast.md)。该检查点闭合 2,868 个分片，开放 204 个分片。
- [本次整理的 GitHub Actions](https://github.com/stormwhip/PerfectNumbers/actions/runs/45618993851)已通过。干净检出验证了 255 个登记证书的摘要与分片投影、SupportSplit 条件排除、历史精确审计及 Python、C++ 回归。
- PR #5 的已验收隔离重放与原始摘要见[发布审计](../Research/Midday/ReleaseAudit.md)。

## 2026-11-24 Euler-source interval replay

- Baseline commit: `37eb94b0a2cd18daed980b902fd913da3420e434`. The input derives from the checked-in exact-exponent exclusions and open shard manifests.
- Replay: Python 3.11.9 on Windows, `python Research/EulerSourceIntervals/VerifyEulerSourceIntervals2400.py --output Build/AuditEulerSourceIntervals2400.json`.
- Root 3: 350 input exponents, 48 with expanded coverage, 3,473 additional Euler-one valuation combinations. Root 5: 183 input exponents, 28 with expanded coverage, 717 additional combinations. The comparison is against the direct valuation and size bound.
- For `(3,1330)`, six exact first-power factors checked. The internal-source replay excludes `f = c` for `s = 1284..1330` and `c = 1` for `s = 1327..1330`. These are branch-level results. See the [historical source-interval report](https://github.com/stormwhip/PerfectNumbers/blob/ea08da38e38ab3309da4360ea2bb60ecb616a025/Documentation/ResearchReport2400.md).

## 2026-11-23 Indicator-capacity proof replay

Replaying the supplied Gemini verifier reproduced its reported 96 exclusions and 29 closures. The corrected verifier prices valuations supplied by factors of the root divisor, handles missing indicator targets in each Euler/supplier branch, and rechecks the supplied rational flows. The merged replay accepted 74 actual exponents and 18 previously open shards. The C++17 generator reproduced both certificate files byte for byte. Seven verifier regression groups passed locally. See the [proof and replay instructions](../Research/IndicatorCapacity/Readme.md).

## Experiment 000 — Repository Reorganization

- Date: 2026-11-22
- Purpose: Normalize the repository into English PascalCase paths; preserve all original source versions and the original PDF.
- Inputs: repository commit `1c7d0661ff1356105e5395b3bb02c49394491ee6`.
- Change: relocate C++, Python, report and reference files; update workflow references and README; make expensive workflows manual.
- Verification: Git tree blob-SHA preservation for relocated source files. Compilation and large-data experiments are pending.
- Proof impact: **none**. No new bound is claimed.

## 2026-11-22 — Independent proof framework and PascalCase structure

- Baseline before renaming: commit `7d7c1c6`. Target: eliminate odd perfect numbers up to `10^2400`.
- Status: original coprime-class certificate independently verified with `log10 N >= 4183.209493`. Original manifest: 3072 top-level exponent shards, no complete independently verified closure.
- Integrated external-pinned Python verifier, SQLite frontier ledger, read-only audit runner, experimental G1 search with V2 frontier codec, and preliminary Worker bridge. Historical proof-tree V21 remains the reference executable.
- Rename `Research/Session20261122/` to `Research/Session20261122/`; rename the local research `README.md` to `Readme.md` while preserving certificate and unmodified prototype blob hashes. Add canonical [current status](../Documentation/CurrentStatus2400.md) and update inbound relative links.
- The directory rewrite and regression workflow do not imply new mathematical results or a 72-hour benchmark.
- Pending: complete SPLIT/LEAF DAG export, original V21 roadblock/conditional LP parity, certified large primes, full original-root acceptance and timing.

## 2026-11-22 — Repository naming and local-link audit

- Base: `7d7c1c6`; repository restructuring commits: `0f9f0c4`, `b19aed8`, `784c07e`.
- Compared old/new remote Git trees: 41 research files relocated, 31 blobs byte-identical and 10 Markdown files updated with status/path references; original/replacement terminal certificate blobs unchanged.
- Current remote tree: 97 tracked files, 20 Markdown documents; all file/folder components meet PascalCase except required GitHub special paths.
- Fetched all 20 Markdown documents and checked relative link targets against the actual remote tree: 0 missing local links.
- Added manual integrity/smoke CI and repository path/link validation script; manual CI remains to be run, so no new Python/C++ test pass is claimed from this restructuring action.
- The mathematical theorem remains `INCOMPLETE_FRONTIER`.

## Imported historical observations (unverified in this session)

- 2012 published reference bound: `10^1500`.
- Historical project handoff reports a V4 15-root proof-tree experiment at exponent 1500 (about 1054 seconds, approximately 33 million branches, zero failed roadblocks).
- Historical handoff reports an LP endgame exponent of about 3129.458561 for the complement of the 15-prime set.
- These entries are not newly reproduced runs. Original claims and parameters are preserved in [historical project snapshot](https://github.com/stormwhip/PerfectNumbers/tree/124ab21449d4afd9d017a32faa9bd27253943c70).

## Future experiment template

Record the date, Git commit SHA, command, compiler and libraries, CPU and memory, dataset SHA-256, root(s), target exponent, wall-clock time, counts of branches and unresolved roadblocks, full terminal output or artifact URI, and a one-line conclusion distinguishing experiment success from a proof claim.

## Experiment 001 — V6 conservative roadblock and residual accounting

- Date: 2026-11-22
- Base: V5 preserved unchanged. New candidate: `Sources/Cpp/ProofTreeV6.cpp`.
- Changes: replace finite-sieve exhaustion with an analytic infinite-tail fractional relaxation; avoid skipping abundance when composite residuals overlap; recompute composite lower size bounds after new factor information; reduce diagnostic atomic contention.
- Tests: `Sources/Cpp/ProofCoreTests.cpp` checks exponent coverage for p=3,7,11,13,17 through a=2048; tests overlapping composite lower-size accounting and a roadblock with ample remaining size.
- Execution: **PASS** — GitHub Actions run 44990984163, commit 9dc5cd68883f7e8d831c1afdc2c819598d4ed288. All six tree versions and the index builder compiled, `ProofCoreTests: OK`, and Python syntax checks passed. Dataset-backed performance comparison has not yet run.
- Proof impact: no new certified unconditional lower bound at this stage.

## Experiment 002 — Retrieved V5 all-root benchmark at exponent 300

- Date (original run): 2026-11-22; date retrieved: 2026-11-22.
- Source commit: `1c7d0661ff1356105e5395b3bb02c49394491ee6`.
- Workflow: [Run 44990168041](https://github.com/stormwhip/PerfectNumbers/actions/runs/44990168041), `workflow_dispatch`.
- Inputs: `exponent=300`, `prime=all`, 2 GitHub Actions CPU threads.
- Data: 106,206,170 lines, 41,322,879 factor groups; snapshot SHA-256 pinned in `Readme.md`.
- Result: all 15 roots printed `PROVEN` with `failed_rb=0`.
- Total reported branches: **13,250**, circular branches: **0**, tree elapsed: **0.390215 s** (excluding database download and indexing).
- Status: real retrieved execution log, **not** a proof-grade independent verification of all mathematical assumptions.

## Experiment 003 — Retrieved Python LP and interval-dual execution

- Date (original run): 2026-11-22; date retrieved: 2026-11-22.
- Source commit: `1c7d0661ff1356105e5395b3bb02c49394491ee6`.
- Workflow: [Run 44990184125](https://github.com/stormwhip/PerfectNumbers/actions/runs/44990184125).
- Code: historical Python baseline, ablation and interval-certificate scripts (now under `Sources/Python`).
- Reported floating LP objective: \(\log_{10}N =3129.458561\) for the forbidden-prime-free complementary case.
- Reported interval-dual lower endpoint: \(\log_{10}N =3129.458561\) after rounding to six decimals; floating minus certified value \(7.77\times10^{-8}\).
- Historical Roadblock 2 numerical scan: transition at prime `859`; this threshold scan itself used floating optimization.
- Result: **the programs ran and produced these values**. Independent verification of every LP relaxation constraint, infinite-tail argument and certificate rounding is still pending.

## Experiment 004 — V7 block-parallel circular cases (code candidate)

- Date: 2026-11-22.
- Base: V6 preserved unchanged; V7 is a separate code version.
- Change: partition large roadblock prime cases into disjoint ordered blocks. Each task starts from the forbidden-prefix state of all earlier prime cases; within a block the original sequential exclusion order is retained. Task submissions are throttled to limit memory overhead.
- Activation: circular roadblock bound `b > 2000`, at least 256 eligible primes, and more than one OpenMP thread.
- Validation: PASS in [source quality run 44991317752](https://github.com/stormwhip/PerfectNumbers/actions/runs/44991317752), commit `9002859367742813d9fb15f91a946d8ef2a45a9e`: indexer and V1–V7 compiled, `ProofCoreTests: OK`, `ProofCoreTestsV7: OK`, and Python syntax check passed. Dataset-backed comparison and independent prefix-partition review remain pending.
- Performance rationale: improve utilization of multi-core hosts for heavy nested circular searches.

## Experiment 005 — Bounded exponent 2201 targeted probe

- Launched 2026-11-22 from commit `f04f35e99081d5c0a3ceb1440788ca15598c516f`.
- Workflow: [Run 44991101998](https://github.com/stormwhip/PerfectNumbers/actions/runs/44991101998).
- Uses the checksum-pinned factor database and both V5 and V6.
- Intended runs: V5/V6 at exponent 1000, root 17 (35s cap each); V6 at exponent 2201 for roots 17 and 307 (120s cap each).
- Each root result is classified as `TREE_SUCCESS`, `UNRESOLVED`, or `TIMEOUT`. A timeout is inconclusive; individual successes do not constitute the complete all-root proof.
- Final result: workflow completed successfully as a bounded diagnostic, with the following per-case results:
  - V5, exponent 1000, root 17: `TREE_SUCCESS`; 2,770 branches; circular 0; 0 failed roadblocks; 2.28969 s.
  - V6, exponent 1000, root 17: `TREE_SUCCESS`; 2,770 branches; circular 0; 0 failed roadblocks; 2.25512 s.
  - V6, exponent 2201, root 17: `TIMEOUT` after 120 s; no completed root result.
  - V6, exponent 2201, root 307: `TIMEOUT` after 120 s; no completed root result.
- The database checksum passed and the index builder reported 106,206,170 lines / 41,322,879 groups.
- Logs: [Run 44991101998](https://github.com/stormwhip/PerfectNumbers/actions/runs/44991101998) (artifact `TargetedProbeLogs`). The timeout cases had no periodic progress counters, motivating progress instrumentation in a subsequent version.

## Experiment 006 — V8 periodic progress diagnostics (planned)

- Date: 2026-11-22.
- Source: `Sources/Cpp/ProofTreeV8.cpp`, based on V7 and preserving prior versions.
- Modification: independent timer reporter emits flushed `[PROGRESS]` events every 10 seconds with total and circular branch counts, failed roadblock count, maximum roadblock prime bound, and elapsed wall time.
- Purpose: characterize the bottleneck on exponent-2201 roots 17 and 307 even when a bounded experiment times out.
- Planned probe: 60-second cap per root, fixed factorization snapshot, 2 OpenMP threads, uploaded logs.
- Validation: **PASS**, [GitHub Actions 44991559025](https://github.com/stormwhip/PerfectNumbers/actions/runs/44991559025), index builder and V1–V8 compiled, core tests and Python syntax passed.
- Results: [Run 44991559032](https://github.com/stormwhip/PerfectNumbers/actions/runs/44991559032), fixed checksum database of 106,206,170 entries and 41,322,879 groups; V8 at exponent 2201, root 17: **TIMEOUT** after 60 seconds; at elapsed 50 s, 403,628 total branches, 0 circular, 0 failed roadblocks, maximum roadblock bound 3. Root 307: **TIMEOUT** after 60 seconds; at elapsed 50 s, 412,952 total branches, 7,974 circular, 0 failed roadblocks, maximum roadblock bound 29. The `TargetedProbeLogs` artifact in the workflow contains 10-second progress logs.
- Bottleneck: the first 50 seconds are dominated by ordinary factor-chain DFS, not by the heavy roadblock path (`b > 2000`) targeted in V7. Future work should optimize ordinary DFS task scheduling.

## Experiment 007 — V9 bounded deep task scheduling (candidate)

- Date: 2026-11-22.
- Base: `ProofTreeV8.cpp`; original V8 remains available unchanged for comparison.
- Mechanism: allow independent exponent branches to become OpenMP tasks through depth 11; cap outstanding task reservations at eight per available thread. When the queue is at capacity, execute locally; task completion always releases reservations. Preserve the same exponent enumeration and contradiction checks.
- Motivation: root-17 and root-307 searches at exponent 2201 show hundreds of thousands of ordinary DFS branches during short probes.
- Validation: source quality checks **PASS** in [run 44991821429](https://github.com/stormwhip/PerfectNumbers/actions/runs/44991821429) (V1–V9 compilation, core tests, Python syntax). Matched root/exponent *time-capped* benchmark [44991855026](https://github.com/stormwhip/PerfectNumbers/actions/runs/44991855026): all four trials TIMEOUT after 35 seconds at exponent 2201. At 30 seconds p=17 V8 222,022 branches, V9 245,875 (+10.7%); p=307 V8 233,773 branches with 6,443 circular and V9 299,786 with 0 circular (+28.2%). Parallel visit order differs, so branch-count growth is **not proof of an end-to-end performance improvement**. Full terminating-case comparison is pending.
- Status: compiled and bounded diagnostics complete; no full-search acceleration or new proof certificate established.

## Experiment 008 — Completed-case V8/V9 timing comparison

- Date: 2026-11-22.
- Source: [GitHub Actions run 44992192309](https://github.com/stormwhip/PerfectNumbers/actions/runs/44992192309), commit `11d07509166cf1fe24f900a7a2a7b084f6f534`.
- Environment: Ubuntu GitHub Actions 2 threads, OMP_NUM_THREADS=2, GMP + zlib, checksum-pinned factor database.
- Target: exponent 1000; two separately selected roots (each root tested in the same historical forbidden order).
- Root 17: V8 `PROVEN`, 2,770 branches, 0 circular, 0 failed roadblocks, **2.29845 s**; V9 `PROVEN`, 2,770 branches, 0 circular, 0 failed roadblocks, **2.25049 s** (single-run time reduction **2.09%**).
- Root 307: V8 `PROVEN`, 1,531 branches, 0 circular, 0 failed roadblocks, **1.15197 s**; V9 `PROVEN`, 1,531 branches, 0 circular, 0 failed roadblocks, **1.13924 s** (single-run time reduction **1.11%**).
- Full logs archived as `CompletedCaseBenchmarkLogs` in the run.
- Interpretation: correct matching counters for the two completed roots, limited performance improvement at exponent 1000; single trials are susceptible to timing variation. Full unconditional proof at exponent 2201 remains incomplete.
- Future priorities: independent proof audit of arithmetic bounds and exponent coverage; new mathematically stronger pruning; longer tests of V9 on high-exponent bottlenecks.

## Experiment 009 — Eight-prime LP complement certificate candidate

- Date: 2026-11-22.
- GitHub Actions: [Run 44993433027](https://github.com/stormwhip/PerfectNumbers/actions/runs/44993433027); source commit `1cef5b26c356149bc7460f3c5cbc2e56e8330bb5`.
- Program: `Sources/Python/PrimeSetSearch.py` using `solve_and_certify`, `P_max=4000`, `a_cut=16`, and `certify=True` on final candidates.
- Goal: find reduced forbidden-prime sets with complement LP bound exceeding \(10^{2300}\).
- Both unrestricted greedy deletion and forced-delete-127 start converged to
  \(S_* = \{3,5,7,11,13,17,19,31\}\).
- Removed seven roots \(\{61,97,127,307,331,1093,398581\}\).
- Floating LP lower-bound exponent: **2390.111019072194**.
- Reported interval-dual lower-bound exponent: **2390.1110142932844**.
- Margin over exponent 2300: **90.1110142932844**.
- LP computation time: 8.997 seconds.
- The 7-prime core \(\{3,5,7,11,13,17,19\}\) gave float LP exponent **1936.450754**; whether a different seven-prime set can certify the target requires separate proof or exhaustive check.
- Status: **computational interval-dual result**; independently verify LP modeling, interval rounding and every forced-factor implication. No new unconditional odd-perfect-number bound has yet been proved.
- Next: use reduced-set tree branches with recorded order; benchmark root costs and validate the mathematical proof before claiming a speedup.

## Experiment 010 — V10 prime-adic obligation pruning prototype

- Date: 2026-11-22.
- Source candidate: `Sources/Cpp/ProofTreeV10.cpp`, preserves the full original 15-root ordering for isolated V9/V10 comparisons.
- Mathematical rule: for each known prime q, maintain the sum of known q-adic valuations from already established divisor-sum components; use Euler exponent parity and inexact-branch divisibility to calculate the smallest compatible exponent.
- Conservative special-prime adjustment: charge ordinary minimum exponents for all factors, then subtract the single largest possible positive saving for one Euler-special prime.
- Exact branch contradictions: reject a fixed exponent smaller than its cumulative forced valuation.
- Tests: `ProofCoreTestsV10.cpp` passed in [source quality run 44993665806](https://github.com/stormwhip/PerfectNumbers/actions/runs/44993665806).
- Dataset benchmark: [Run 44993733799](https://github.com/stormwhip/PerfectNumbers/actions/runs/44993733799), same pinned index and two threads. Exponent 1000, root 17: both PROVEN, 2770 branches, V9 2.32457 s, V10 2.23843 s. Exponent 1000, root 307: both PROVEN, 1531 branches, V9 1.14050 s, V10 1.15975 s. Exponent 1500, root 307: both PROVEN, 16490 branches, V9 8.27487 s, V10 8.31438 s. Exponent 2201, root 17: both timed out at 30 s; at the 20-second progress point, V9 had visited 228782 branches and V10 197448. Partial traversal rates are affected by parallel scheduling.
- Conclusion: no meaningful valuation-induced reduction in branches on completed test roots; the theoretical cut is sound under factorization assumptions, but its cost is not yet justified by these workloads.
- Dependency: source factor primality and arithmetic decision bounds still require independent verification before promoting V10 to a mathematical proof.

## Experiment 011 — Reduced-root proof-tree prototype (pending run)

- Date: 2026-11-22.
- Source: `ProofTreeReduced.cpp` retains V9's algorithm with root order filtered to \(19,7,11,31,13,3,5,17\).
- Research question: do seven removed top-level roots reduce or increase *total* tree runtime after removing their forbidden-prime constraints from the other roots?
- Benchmark: `ReducedRootBenchmark.yml` compares the complete 15-root and reduced eight-root trees at exponents 300 and 500, each with a fixed time cap and checksum-pinned database.
- Important distinction: total proof-tree branch counts and run times depend on the forbidden set; the number of roots alone is not a performance metric.
- Status: compiled and tested in [quality run 44993825335](https://github.com/stormwhip/PerfectNumbers/actions/runs/44993825335); dataset-backed full-root comparisons [run 44993825296](https://github.com/stormwhip/PerfectNumbers/actions/runs/44993825296) completed for both target exponents.
- Exponent 300: original V9 15 roots, 13,250 branches, **0.412029 s**; reduced eight-root tree, 14,238 branches, **0.454519 s**. All tested roots PROVEN and no unresolved roadblocks.
- Exponent 500: original V9 15 roots, 37,208 branches, **5.09176 s**; reduced eight-root tree, 40,733 branches, **5.5008 s**. All tested roots PROVEN and no unresolved roadblocks.
- Outcome: removing seven roots made the other root trees larger, resulting in a **slight slowdown** in these two low-exponent trials. An LP-certified smaller prime set alone does not guarantee faster factor-chain searches. Optimize branch ordering and introduce stronger branch cuts before expecting an end-to-end gain.

## Experiment 012 — Exhaustive root-order subset DP (queued)

- Date: 2026-11-22.
- V11 separates `ROOT_ORDER` from fixed `CIRC_ORDER`, making transition cost \(C(F,p)\) depend only on subset F and next root p.
- `RootOrderProfiler.cpp` evaluates all 1024 complete transitions at exponent 300 with one thread and a cold per-edge factorization cache.
- `RootOrderOptimizer.py` runs exact subset DP twice: minimizing branch count (time tie-break) and minimizing measured seconds (branch-count tie-break).
- Dataset: pinned `checkfacts.txt.gz` SHA-256 `ff1e84b119949ffcce57b29616d57ed5d03793ad3e4f74f1b203ad0e809f4119`.
- Workflow: [RootOrderOptimization.yml](https://github.com/stormwhip/PerfectNumbers/tree/124ab21449d4afd9d017a32faa9bd27253943c70).
- Status: source validation and exhaustive profile pending.

## Experiment 013 — Affine state-level LP dual certificates (prototype)

- Date: 2026-11-22.
- For each root-prefix subset \(F\subseteq S_*\), generate one interval-checked dual certificate for the LP with abundance target \(R=2\).
- The same dual multipliers remain feasible when only the abundance RHS changes, yielding a reusable affine lower bound \(L_F(R)=c_F+\lambda_F\ln R\).
- The generator checks 256 prefix masks and compares the affine dual against primal LP objectives at five abundance targets \(R\in\{1.1,1.25,1.5,2,3\}\).
- Runtime DFS can evaluate this bound in constant time using a safe upper bound on the abundancy of already fixed prime powers. The LP deliberately retains all primes outside prefix F, including state-forbidden and already-fixed primes, making it a relaxation.
- Status: Python certificate generation and C++ integration pending.

## Experiment 012 result — Exact subset DP and full-tree validation

- Date: 2026-11-22.
- Exhaustive profile: [Run 44995685025](https://github.com/stormwhip/PerfectNumbers/actions/runs/44995685025), all 1024 transitions PROVEN at exponent 300.
- Exact DP result for exponent 300: both branch-count and measured-time objectives selected \(19,11,7,31,13,3,5,17\), with predicted 14,168 branches and 0.540929 seconds from cold-cache edge sums.
- Complete-tree comparison: [Run 44995684900](https://github.com/stormwhip/PerfectNumbers/actions/runs/44995684900).
- Exponent 300: canonical order 14,238 branches / 0.687752 s; DP order 14,168 branches / 0.644600 s.
- Exponent 500: canonical order 40,733 branches / 7.99203 s; exponent-300 DP order 41,271 branches / 7.80897 s.
- Interpretation: the DP order gives a modest improvement at exponent 300; the exponent-300 optimum does not minimize branch count at exponent 500. A target-specific profile is required. Wall time improved slightly at 500 despite 1.32% more branches, consistent with ordering/cache effects.

## Experiment 015 — Target-specific root-order profile at exponent 500 (queued)

- Date: 2026-11-22.
- Rationale: the exponent-300 optimum increased the branch count at exponent 500, so optimize the exact target used in the next test.
- Method: measure all 1024 subset transitions at exponent 500 with one thread and cold factorization cache per edge; run exact branch-count and elapsed-time subset DP.
- Workflow: [RootOrderOptimization500.yml](https://github.com/stormwhip/PerfectNumbers/tree/124ab21449d4afd9d017a32faa9bd27253943c70).

## Experiment 016 — Dual variable-removal gains (V13, pending)

- Date: 2026-11-22.
- For each prefix LP, compute an interval enclosure of every variable's reduced cost.
- If the reduced-cost interval is strictly negative, deleting that variable removes a guaranteed negative upper-bound penalty from the dual objective. The lower endpoint of this gain is accumulated by prime.
- At each state, remove LP variables for primes already forbidden or already represented in the branched set. The original dual remains feasible for the reduced variable set; the gain is added only when the entire reduced-cost interval is negative.
- V13 benchmark compares against V12 on identical root order and targets.
- Status: proof-core tests, certificate generation, and full-root performance pending.

## Experiment 014 result — Affine state-level LP pruning (V12)

- Date: 2026-11-22.
- Certificate generation: [Run 44996209525](https://github.com/stormwhip/PerfectNumbers/actions/runs/44996209525), all 256 prefix certificates generated; direct primal checks at five abundance targets completed.
- Matched-root benchmark: same optimized root order, two threads; [run 44996209525](https://github.com/stormwhip/PerfectNumbers/actions/runs/44996209525).
- Exponent 1000 root 17: V11 7,709 branches / 4.01683 s; V12 7,709 / 3.93147 s; 0 LP cuts.
- Exponent 1000 root 31: V11 21,408 / 9.97656 s; V12 21,408 / 9.95329 s; 0 LP cuts.
- Exponent 1500 root 17: V11 187,909 / 33.9337 s; V12 187,909 / 33.7992 s; V12 added 4 state-level LP cuts.
- Exponent 2201 root 17: both versions timed out at 30 seconds; no completion claim.
- Conclusion: affine LP cut is valid as a relaxation and executes correctly, but its first form provides only marginal gains. V13 adds certified dual gains from removing variables belonging to state-forbidden or already-branched primes.

## Experiment 015 result — Exponent-500 exact root-order DP

- Date: 2026-11-22.
- Completed GitHub Actions [run 44996427816](https://github.com/stormwhip/PerfectNumbers/actions/runs/44996427816).
- All **1024/1024** directed subset transitions completed PROVEN at exponent 500.
- Branch-count-minimizing order: `19,7,11,31,13,3,5,17`, **40,733** branches (summed single-root edges), cost sum **9.184198 s** on the serial cold-cache profiler.
- Measured-time-minimizing order: `19,11,7,31,13,3,5,17`, **41,271** branches, measured-cost sum **9.053779 s**.
- This differs from the exponent-300 branch optimum and reconfirms that ordering optima are target-dependent; the 500 timing advantage of approximately 1.42% is a profile-based estimate, not a fresh complete-tree timing benchmark.
- The branch-minimizing order matches the canonical reduced-root order at exponent 500. Root order alone has not produced a large performance breakthrough.
 
## Experiment 017 — Early-state dual and forced-prime cuts (bounded experiment)

- Date: 2026-11-22.
- Source: `ProofTreeV14.cpp` (moves previously certified affine LP test before forced-prime branching) and `ProofTreeV15.cpp` (adds per-prime forced-option reduced-cost gain), keeping V13 as baseline.
- Model: prefix duals for masks 7 and 127 from the same LP implementation; all other masks use trivial zero affine lower bounds, explicitly recorded by the generator.
- Certificates: `TargetedPrefixCertificates.py` emits `PrefixDualBounds.csv`, `PrefixDualVariableGains.csv`, and `PrefixDualForcedGains.csv`.
- The mathematical gain formula and conditions are documented in `Documentation/ForcedPrimeDualCuts.md`.
- Source compilation and core tests: [Quality run 44998627399](https://github.com/stormwhip/PerfectNumbers/actions/runs/44998627399) **PASS**, including `ProofCoreTestsV14: OK` and `ProofCoreTestsV15: OK`. An earlier quality run had an incorrectly initialized test state; the test fixture was corrected, while the V14/V15 proof-tree source code was unchanged.
- Dataset-backed benchmark: [run 44998508242](https://github.com/stormwhip/PerfectNumbers/actions/runs/44998508242), fixed checksum, two threads; test results to follow.

## Experiment 017 result — V13 / V14 / V15 early-state LP comparison

- Completed [GitHub Actions run 44998508242](https://github.com/stormwhip/PerfectNumbers/actions/runs/44998508242) on 2026-11-22; original run source commit `6f280b542fe004725f141cb4e60b16740a1795d5`.
- All three sources used the same root order \(19,7,11,31,13,3,5,17\), the same checksum-pinned factor database and two OpenMP threads. The targeted certificate generator computed genuinely interval-derived affine bounds for masks **7** and **127**, with 254 safe zero-bound placeholders.
- Generated certificate: mask **7** (forbidden 19,7,11), \(L\approx19.36078970\); mask **127** (forbidden the first seven roots), interval-dual lower exponent **1644.682315669432**. Two-mask generation emitted 119 variable-deletion gains and 1396 forced-prime gains; counts include many primes not reached by benchmark states.
- Exponent **1000**, root **17**: V13 PROVEN, 7,709 branches, 6.03015s, 0 LP cuts; V14 PROVEN, **0 branches**, 0.006410s, 1 early LP cut; V15 PROVEN, **0 branches**, 0.000328s, 1 early LP cut. Single-run submillisecond time is unstable and not an overall tree-speedup measure.
- Exponent **1000**, root **31**: all three PROVEN, **21,408 branches**; times V13 15.192s, V14 15.204s, V15 15.236s; **0 LP cuts** for each.
- Exponent **1500**, root **17**: V13 PROVEN, **187,909 branches**, 52.102s, 4 late LP cuts; V14 PROVEN, **0 branches**, 0.005236s, 1 early LP cut; V15 PROVEN, **0 branches**, 0.005872s, 1 early LP cut. The seven-prime complementary LP bound exceeds \(10^{1500}\), so a first-node cut is mathematically expected; this is a **root-specific simplification**, not evidence for exponent 2300.
- Exponent **2201**, root **17**: all versions TIMEOUT after 30s. At 20s progress: V13 348,799 visited branches, V14 252,930, V15 330,134. Parallel visitation order differs; incomplete counters cannot determine final speedups. No completed root proof or bound improvement at 2201/2300.
- **Conclusion**: early application of the already available affine LP correctly removes a redundant late root for bounds below 1644.68; this insight provides a useful terminal condition for root-order DP at moderate targets. For the intended exponent 2300, we need a substantially stronger state-conditioned LP or separate factor-chain pruning.
- Quality assurance: first V15 test fixture inherited a nonzero known-size field and failed its assertion; the fixture was reset in commit `b4b966848c49bdebfe71c4ba5ba25b0710e32ba2`. [Run 44998627399](https://github.com/stormwhip/PerfectNumbers/actions/runs/44998627399) passed V13/V14/V15 regression tests plus all legacy core checks.

## Experiment 018 — Corrected interval arithmetic for forced-prime LP gains

- Date: 2026-11-22.
- Audit finding: V15 used reduced-cost lower endpoints in both the forced minimum and the baseline penalty. Subtracting a lower bound for the baseline penalty can overstate the forced-prime gain. V15 forced-gain tables are therefore marked non-proof-grade.
- Corrected bound for intervals \(r_i\in[\ell_i,u_i]\):
  \[
  G_q\ge \min_i\ell_i-\sum_i\min(0,u_i).
  \]
- Added `forced_prime_gain_lower` using outward-rounded endpoint conversion and accumulation in `DualGainBounds.py`, exhaustive endpoint regression tests, and V16 C++ accumulation with downward rounding.
- V16 benchmark regenerates the two targeted prefix certificates from the corrected function and compares V13/V14/V15/V16 at exponents 1000, 1500, 2201, and 2300.
- Workflow: [ForcedPrimeLpBenchmark.yml](https://github.com/stormwhip/PerfectNumbers/tree/124ab21449d4afd9d017a32faa9bd27253943c70).
- Status: implementation committed; source tests and corrected dataset-backed benchmark pending.

## Experiment 019 — Strengthened eight-prime complement LP crosses exponent 2400

- Date: 2026-11-22. [Initial conditional test 45000659931](https://github.com/stormwhip/PerfectNumbers/actions/runs/45000659931); strengthened-and-repeated [run 45001172416](https://github.com/stormwhip/PerfectNumbers/actions/runs/45001172416).
- Source: `Sources/Python/IntervalCertificate61.py`, a separate auditable LP fork. For precisely `p=61` and exponents `a=10,12`, factor the divisor sums even though `p^a\ge 10^{14}`, adding the resulting exact forced-prime implications to the same LP.
- `sigma(61^10)=199*859*4242586390571`; `sigma(61^12)=187123*14421466756460791`. [Independent exact-product and deterministic-sized primality checks](../Sources/Python/Prime61FactorChecks.py) passed in run 45001172416. All factors are below `2^64`.
- Previously, eight-prime complement `S8={3,5,7,11,13,17,19,31}` had interval-dual exponent lower endpoint **2390.111014293284**. The **enhanced, unconditional-on-61** complement LP gives **2400.822998027028**, exceeding target 2400 by **0.822998027028**. This is a complement-only computational certificate, **not an unconditional OPN bound**.
- The strengthened LP simultaneously reports these exponent-61 subcases, all assuming `N` coprime to `S8`: `61^6 || N`: **2425.846325041447**; `61^10 || N`: **2465.876803180284**; `61^12 || N`: **2511.641527478704**; `nu_61(N)>=16`: **2400.822993303349**; `nu_61(N)>=10`: **2400.822993303349**.
- Exhaustiveness of 61 exponent partition: all odd exponents imply forbidden 31 since `61=-1 mod 31`; even exponents 2,4,8,14 imply one of forbidden `3,5,13,19` through the exact `sigma` identities or `sigma(61^2)|sigma(61^14)`. Remaining possibilities are 6,10,12, and even >=16.
- **Next mathematical gate**: independently audit the entire LP primal relaxation (finite-exponent options, tail, every implication) and recheck a machine-readable dual witness using exact/interval arithmetic; separately finish all eight containing-prime proof trees at exponent 2400. The current 0.823 exponent margin should not be reported as a completed theorem before these steps.

## Experiment 020 — V17 Euler-special-slot coupling (pilot)

- Date: 2026-11-22. Source `ProofTreeV17.cpp`, distinct from V16's corrected independent forced-prime gains.
- For every forced unbranched prime `q`, store interval lower bounds of the cheapest ordinary and Euler-special option, and an upper bound on its baseline negative reduced-cost penalty.
- Since **at most one** forced prime may be special, joint minimum selected reduced cost is bounded by `sum(o_q)-max(0,max_q(o_q-s_q))`, or `sum(o_q)` if the special slot has already been consumed. Its difference from the upper baseline penalty is an outward-rounded LP gain. This **replaces** V16's independent forced gain; the gains are never double-counted.
- Synthetic C++ regression and exhaustive endpoint Python tests pass. First data-backed pilot failed due a V16-only test-fixture leftover. Second pilot failed when the CSV loader rejected subnormal floats and CRLF row endings; both implementation-level issues were corrected in isolated V17 files. Latest pilot [45001125412](https://github.com/stormwhip/PerfectNumbers/actions/runs/45001125412) is the expected decisive comparison.
- The pilot uses two actual prefix dual certificates (masks 7 and 127) and 254 explicitly trivial safe zero lower bounds; complete 256-mask integration is a separate future step.

## Experiment 020 result — V16 versus V17 Euler-coupled pilot

- Date: 2026-11-22. Completed [GitHub Actions run 45001125412](https://github.com/stormwhip/PerfectNumbers/actions/runs/45001125412), same fixed data SHA-256, 2 OpenMP threads, target-prefix LP certificates for masks 7 and 127.
- Source checks: **PASS** in [45001125407](https://github.com/stormwhip/PerfectNumbers/actions/runs/45001125407). Pilot includes `ProofCoreTestsV17: OK`, `EulerDualTests: OK`.
- Three prototype fixes were needed before valid dataset-backed comparison: adapt a V16 test fixture to V17's replaced gain, accept subnormal CSV values, and permit Python csv.writer's CRLF endings in the strict numeric parser. The workflow now fails when any previously-unexpected test case returns UNRESOLVED, rather than merely logging the exception.
- **Exponent 1000, root 31:** V16 PROVEN 21,408 branches, 15.2643s, 0 LP cuts; V17 PROVEN 21,408 branches, 15.1971s, 0 LP cuts.
- **Exponent 1500, root 17:** V16 and V17 PROVEN with 0 branches and one first-node LP cut; times 0.0039564s versus 0.00395872s respectively (unreliable at this duration).
- **Exponent 2201, root 17:** both TIMEOUT at 30s. At 20s, V16 had visited 334,635 branches and reported 6,398 LP cuts; V17 333,745 branches and 6,446 cuts. Incomplete traversal numbers are sensitive to scheduling.
- **Exponent 2300, root 17:** both TIMEOUT at 30s. At 20s, V16 had visited 294,456 branches and reported 566 LP cuts; V17 268,547 branches and 315 cuts. **Do not interpret the lower visited-node count as a speedup**, since neither search completed.
- **Outcome:** the coupled-dual formula and its regression tests are valid computational prototypes, but **no substantive end-to-end runtime improvement has been demonstrated** at the two terminating cases, nor a completed root proof at 2201/2300. The augmented eight-prime complementary LP result >2400 (experiment 019) is the stronger research finding this round.


## Experiment 2026-11-22 — Certified one-node root contradictions and root-order optimization

- Objective: close canonical root shards using independently checkable exact integer arithmetic before invoking the factor-chain search. Root set fixed at `{3,5,7,11,13,17,19,31}`, current order `(19,7,11,31,13,3,5,17)`, target `10^2400`.
- Formal certificate 1, `FORBIDDEN_FACTOR`: `q` is a forbidden earlier odd root dividing `sigma(p^d)`, so `q|N`, contradiction.
- Formal certificate 2, `SIGMA_DIVISOR_SIZE`: since `sigma(p^d)|sigma(p^e)|2N`, and `gcd(p,sigma(p^d))=1`, `p^d*odd(sigma(p^d))|N`. Strictly greater than `10^2400` is a complete one-node contradiction.
- Local independent pure-Python exact integer census (canonical 3,072 options): 14 forbidden-factor branches and 1,382 sigma-size branches, with no overlap. Thus 1,396 direct mathematical closures (45.44%) and 1,676 remaining open at top level. Breakdown by root: 19→129, 7→191, 11→152, 31→116, 13→146, 3→311, 5→217, 17→134.
- Root-order subset DP and exhaustive 40,320 permutations: original root set current combined 1,396, optimum 1,397; replacement root set current combined 1,390, optimum 1,393. Production V21 order is unchanged.
- An additional trial incorporating squared forced factors from small divisors `q<=5000` into these root-level size certificates found **0 extra closures** over 1,396, so it is not enabled. This was a finite pilot, not a universal impossibility result.
- Fixed missing `SigmaPrecheck.hpp` include path in experimental Frontier C++; implemented overflow-safe modular sigma geometric sum and checked equivalent local C++ source against GMP in 36,100 exact cases (PASS). Pushed repository test source and updated manual CI workflow.
- Added `DirectRootClosures2400.py`, `DirectRootClosuresTests.py`, `AuditDirectRoot2400.py`, `RootOrderDirectClosureDP.py`; extended `IndependentVerifierV2.py` and `AuditRunner2400.py` to accept mathematically verified one-node DAGs without relying on solver `PROVEN` status.
- Current validation: independent local integer experiments and local C++ GMP differential test passed. **GitHub-side direct Python verifier tests, the archived terminal-certificate + 3,072-shard audit, and the updated repository CI have not yet been run in this session.** No completed 72-hour proof or unconditional bound is claimed.
- Detailed proof, reproduction commands and open problems: [DirectRootClosure2400.md](../Research/Session20261122/Reports/DirectRootClosure2400.md).

## 2026-11-23 — Cyclotomic finite-quotient closure pilot

- Derived the restriction `q = 1 (mod 2(d+1))` for every prime factor of `sigma(p^d)=Phi_{d+1}(p)` when `d+1` is odd prime and greater than `p`.
- Bounded `sigma(A)/A` by the exact rational expression `2m/(2m-C)`, where `C=1+ceil(log2(omega_upper(A)))`, without factoring the 1,000+-digit integer `A`.
- Enumerated every admissible odd quotient `Q=N/(p^d A)` for three previously open tasks, using exact abundance, Euler structure, sigma forcing and forbidden-root contradictions: `(19,936):705908`, `(11,1150):28471`, `(11,1152):2`. All **734,381** candidates were excluded.
- New verifier leaf: `FINITE_QUOTIENT_CYCLOTOMIC`, restricted to the three fixed original-partition root pins. Added `FiniteQuotientClosure2400.py`, independent verifier integration, `FiniteQuotientClosureTests.py`, and manual CI regression entry.
- Current local integer-verified research total: 1,396 immediate certificates + 3 finite exhaustive certificates = **1,399/3,072**; open candidate tasks **1,673**. Fresh GitHub CI/full manifest audit and 72-hour end-to-end verification remain pending; theorem status is `INCOMPLETE_FRONTIER`.
- Proof and reproduction: [FiniteQuotientCyclotomic2400.md](../Research/Session20261122/Reports/FiniteQuotientCyclotomic2400.md).


## 2026-11-23 — Certified forced-prime exponent closure and bounded progression scan

- Root order \`(19,7,11,31,13,3,5,17)\`; last full auditable census: 1,628 accepted, 1,444 open out of 3,072.
- Independent exact integer proof for previously open \`P3_I00368\` (\`p=3,d=2476\`): \`q=980893\` is prime and divides \`sigma(3^2476)\` to exact valuation one. Size bound requires \`v_q(N)<=7\`. Legal exponent cases \`1,2,4,5,6\` each contradict a forbidden prime divisor of \`sigma(q^e)\` or \`lcm(3^d*sigma(3^d),q^e,sigma(3^d)*odd(sigma(q^e))) > 10^2400\`. Exact integers were checked locally; forced LCMs have 2,405 and 2,429 decimal digits for exponents 4 and 6.
- Independent root-only certificate implementation, verifier rule \`FORCED_PRIME_EXPONENT_EXHAUSTION\`, positive/negative regression, and CI smoke command committed. Expected direct-root census 1,448 (formerly 1,447); full merged audit is projected at 1,629/3,072 accepted but **has not been rerun**. Official completed merged-audit baseline remains 1,628.
- Optimization: when \`m=d+1\` is prime and \`m>p\`, enumerate candidate forced primes only in \`q=1 (mod 2m)\`. Restartable scanner writes JSONL \`PROGRESS\` and \`CLOSED\` witnesses. Its \`SEARCHED_OPEN\` records are inconclusive rather than proofs.
- Local standard-library Python pilot (approximate development-machine wall times): all roots, residual<=500 digits, \`q<=2e6\`: 299 scanned, 4 identified forced-prime closed leaves (three overlapped existing baseline), ~0.38 s; root 3, \`q<=1e8\`, residual<=500: 68 scanned, one closed, ~0.83 s; root 5, \`q<=1e8\`, residual<=1000: 99 scanned, none closed, ~1.75 s. An all-root \`q<=2e9\` development run was interrupted at 120 seconds with only a partial checkpoint and **no full-result claim**.
- New report: [ForcedPrimeExponentPilot2400.md](../Research/Session20261123/Reports/ForcedPrimeExponentPilot2400.md). Runtime verification: \`python3 Research/Session20261122/Python/ForcedPrimeExponentClosure2400.py --verify --root 3 --exponent 2476 --forced-prime 980893\`. Six-hour optional scan: \`python3 -u Research/Session20261122/Python/ForcedPrimeExponentClosure2400.py --root all --prime-limit 2000000000 --residual-digits 1000 --hours 6 --checkpoint Build/ForcedPrimeScan2400.jsonl\`.
- Status remains \`INCOMPLETE_FRONTIER\`; no complete 72h end-to-end run and no unconditional \`10^2400\` theorem.

## 2026-11-23 — Fermat root valuation and supplier proofs at exponent 2400

- Rebuilt all 3,072 canonical shards and 5,090 legal exponents for roots 3 and 5. The standard-library verifier accepted both checked-in CSVs. The standalone multiplicative verifier independently replayed 135 root-3 and 106 root-5 shards.
- Replayed the original coprime certificate and root-class audit. The historical proofs cover 1,629 shards, with 65 in common with the 241 Fermat root proofs. The merged audit added 176 closures and returned 1,805 closed, 1,267 open, and `INCOMPLETE_FRONTIER`.
- Replay commands and proofs are in [FermatRootValuationReport.md](../Research/FermatRootValuation/FermatRootValuationReport.md).

## 2026-11-23 — Supplier-product and valuation-dual batch

- Parent audit: `26cb81d5c95a6d6505b54b3ef78fd52edf920f9d`. Replay with `python3 Research/SupplierBatch/VerifyBatch2400.py --output Build/AuditSummary2400.json`.
- Exact replay added 40 shards via 51 actual-exponent exclusions and six via finite factor trees. The merged audit returned 1,851 closed, 1,221 open, and `INCOMPLETE_FRONTIER`.
- [Proof notes](../Research/SupplierBatch/PerfectNumbers2400BatchReport.md) · [machine-readable audit](../Research/SupplierBatch/BatchAudit2400.json).

## 2026-11-24 — Teichmüller valuation pricing for roots 19, 7, 11, 31, 13

- Parent audit: `Research/IndicatorCapacity/Audit2400.json` (1,869 closed, 1,203 open), replayed in full before the new rule is applied.
- New rule: `v_p(sigma(r^f)) = lambda(r) + v_p((f+1)/o)` with `o = ord_p(r)`. A prime of p-adic level `t` is either `> p^t` or equals the Teichmüller lift `a^(p^(t-1)) mod p^t`. The finitely many lifts that are cheap form a constant deficit `U`, so the non-Euler part of `N` is at least `p^(kappa*K)/U` with `kappa = 2,2,4,2,2`. The Euler branches give `N >= p^(3e)/U` (exponent >= 5) or `(2p^s-1) p^e max(A, p^(kappa(e-s))/U)` (exponent 1).
- Result: 146 new shard closures (19:24, 7:32, 11:42, 31:21, 13:27). The merged audit reproduced 2,015 closed and 1,057 open, with status `INCOMPLETE_FRONTIER`. All six regression groups passed.
- Independent check: a separate computation used digit-by-digit Hensel lifting, SymPy primality testing and exact fractions. It reproduced every new shard ID, its full list of actual exponents and rules, and the remaining manifest. Of the 173 distinct root/exponent pairs covered by the additions, 146 use the new rule and 27 use the prior size inequality.
- Replay: `python3 Research/TeichmullerValuation/AuditTeichmullerValuation2400.py --output Build/AuditTeichmuller2400.json`. Proof: [Readme](../Research/TeichmullerValuation/Readme.md).


## 2026-11-25 晚间：支持集合与指数分割

冻结午间账本 blob `3a7b6812aafed3dddd228c34ed9575324d242887`。精确有理数本地筛选 11,398 个支持组合，基础排除 4,833；一层分割新增 8，低指数二层分割新增 1，余 6,556。未与历史条件叶去重，无完整实际指数/规范分片新增。证明及复验状态见 [SupportSplit](../Research/SupportSplit/Readme.md)，发布版复验器已提交，待干净检出执行。未使用付费计算资源。

## 2026-11-25 根 3 联合模型续研

独立整数验证排除五指数的 E0/E1/E2；42 叶保守重算、5829 来源素数、34972 余块检查已执行。重建最弱叶对偶为 169.4957938419；全池丰度检查发现 7 叶仍低于目标。已保存七叶的共同池实验。新增完整实际指数及闭合分片均为 0。[推导和重放入口](../Research/P3I00193Review/Progress.md)。

## 2026-11-27 Gemini 后续条件增量

输入主线 `79781fc0`。原始 75 项素性证书、六个算术入口与账本断言本地复验 15.36 s；补齐 $(19,58)$ 的混合阶联合定价后，12 个亏格候选及 12 叶严格比较均通过（0.51 s）。历史 C10 回执沿用，未在本轮冷重放大包。接受 $T^{10}$ 条件排除，历史开放路径 11→10。无新增完整键或闭片。详见[审阅](../Research/GeminiFrontier/Review.md)。

## 2026-11-29 凌晨：过夜条件增量与证据审计

- 过夜分支 `overnight-frontier-2400`（冻结 main `1ed12990`，账本基线字段 `495c59f`）新增登记 **19** 条 `VERIFIED_CONDITIONAL`：`(31,268)` 的 `H=3,3|e_3+1,Euler=61` 九终端子域与深度 58/53 无条件整数陈述；`(3,856)` 的 `E3,α=1,m∈{1,5,17},680≤s≤856`（`m=1,5` 全排除，唯一素幸存 `(17,827)` 开放）；`(19,222)` 两条外部 Euler / 平方根作用域奇偶条件（`g≤10^51`、`g≤10^189`）；以及修正后的 `(11,16)` `f=52/60` 精确 `i`-分支（`α=1,i≤11` / `i≤35`，`α≥5` 任意 `i`）。活动条件记录 848 → **867**（最终刷新读数；Results.json 870 = 867+3）。[过夜综合报告](../Research/AstraFinalAfternoon2400/Overnight2400/REPORT.md)
- 撤回：`(11,16)` `f=52/60` 的 v1 整纤维闭合不成立；固定 Euler 形式的 weight-two `t`-价格隐含 `i=0`，正确的外部 Euler `Q(i)=max(5,2t^i-1)` 不等式只闭合上述 `i` 切片。修正后覆盖 29/47、余 18 条首指数，键与 `P11_I00005` 保持开放。[撤回说明](../Research/AstraFinalAfternoon2400/Overnight1116/RETRACTION.md) · [审计回执](../Research/AstraFinalAfternoon2400/Audit/OvernightAudit11x16.md)
- 精确重建但未闭合：`(3,12)` 三终端支（候选表 257/347/801）；`(3,6)` 五分支及 `e=36,l=37` 见证族；`(11,18)` 21 条残余首指数（需残余 `D` 分解或发现数据）；`(19,276)` 余首值 2、8、16、28（共同受阻于 341 位匿名合数 `CB` 的因式分解，可认证根森林下界 1147/1357/1014/1232）；`(31,2)` 数据受阻；`(7,34)` 在研（worker 报告 `f=78` floor 2408，尚未封包/独立审计，不计入结果）。[3,12](../Research/AstraFinalAfternoon2400/Overnight312/Report.md) · [3,6](../Research/AstraFinalAfternoon2400/Overnight36/Report.md) · [11,18](../Research/AstraFinalAfternoon2400/Overnight1118/Report.md) · [19,276](../Research/AstraFinalAfternoon2400/Overnight19276/Report.md)
- 工具与复验：本地 WSL Ubuntu `/home/storm/opn` 的 data-v1 checkfacts 银行经 32 字节 `IdxEntry` + 128 位 hash 协议复验，转储 72 个残余纤维中 14 个完全分解的强制 `D`（`(7,34)` 的基 `77192844961` 不在银行中）；[银行转储说明](../Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/Bank/READMEBank.md)。仓库级引用审计发现 417 个缺失本地目标（389 discovery-only / 21 cosmetic / 7 verifier-missing）：S0 为统一入口 `Research/AstraFinalAfternoon2400/Verify.py` 因缺少 `Audit/Check31Masks.py` 损坏（先行基线缺陷），S2 为 5 个缺失回放程序。[证据审计](../Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/Report.md)
- 最终刷新补充：`(7,34)` v2 部分封包（11/21 首纤维，floor 10^2402–10^2682，开放 {1,4,6,10,16,18,22,24,28,30}；键未闭合，整键闭合也清空 0 片；两独立审计）；`(19,46)` 登记 q^6 纤维 81 对联合价格排除；(31,2) 为 NO-GO（0/12 可认证；h=172 差 66 位、h=280 发现侧差 163 位；h=192 结构性上限 ~10^978），但产出可复用仓库内 ECPP/AGK 生成器 `EcppGen.py`（104 条新认证链，subjects≤109 位；450-bit 素数 166 s）、`Qbank.cpp` 活银行、253,930 sealed ECPP subjects、248,427 preserved forests、565,696 union edges；重封 accepted first-16 森林经 `ForestVerify.py`/`Check31Forest.py` 双验证 exit 0（floor 2411）。
- 账本（最终刷新读数）：`Results.json` 870 条 = 867 条件 + 3 完整键；`OpenFrontier.json` 3031/3072、41 开放、50 键、33 单键片、`INCOMPLETE_FRONTIER`；过夜新增完整键/新闭片均为 0。`python -I -S -B Sources/Python/RepositoryStructureChecks.py` 运行结果仍为基线 58 个既有问题，本次文档编辑未新增问题。所有新验证器均以 `python -I -S -B -X int_max_str_digits=0` 冷跑 exit 0。
