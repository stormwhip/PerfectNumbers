# PerfectNumbers 仓库目录与文件职责

## $(19,30)$ 与分片 P19_I00009

[完整证明与复验命令](../Research/P19I00009/Dec06/Closure.md) · [闭合回执](../Research/P19I00009/Dec06/ClosureReceipt.json) · [当前开放账本](../Research/P19I00009/OpenFrontier.json)。

## $(19,18)$ 与分片 P19_I00006

[完整证明与命令](../Research/P19I00006/Closure.md) · [原始整除分片审计](../Research/P19I00006/Baseline.md) · [首赋值覆盖清单](../Research/P19I00006/Frontier.json) · [闭合后的账本快照](../Research/P19I00006/OpenFrontier.json)。

## PR #40 跨键方法审计

[研究总报告与复验命令](../Research/OpenSourceSolverResearch/CrossKeyAOE/Readme.md) · [子支 47 证书](../Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/README.md) · [圆分原子](../Research/OpenSourceSolverResearch/CrossKeyAOE/Atoms/Readme.md) · [丰度守卫](../Research/OpenSourceSolverResearch/CrossKeyAOE/Guards/Readme.md)。该研究不改变完整键和分片计数。

## PR #38 求解器研究与条件证书

[研究索引与复验入口](../Research/OpenSourceSolverResearch/Readme.md) · [(3,12):B 五个有序子支的证明](../Research/OpenSourceSolverResearch/Closure/Readme.md) · [ProofTreeV23 证明契约](../Research/OpenSourceSolverResearch/ProofTreeV23/Proof.md) · [测试对照](../Research/OpenSourceSolverResearch/ProofTreeV23/Benchmark.md)。该成果不改变完整键和分片计数。

## $(7,18)$ 与分片 P7_I00007

[完整证明与运行命令](../Research/P7I00007/Closure.md) · [原始除数分片到单键余集](../Research/P7I00007/H718Audit/Proof.md) · [Gemini 报告审计](../Research/P7I00007/ResearchReport.md) · [新账本](../Research/P7I00007/OpenFrontier.json)。

## PR #34 条件证明与复验

[最终剩余域](../Research/Dec04Frontier2400/PairedSnapshot.md) · [独立审计](../Research/Dec04Frontier2400/PairedAudit/Report.md) · [离线复验清单](../Research/Dec04Frontier2400/PairedAudit/Cold.md)。A 侧整数树和计价证书位于 `Root1930/`，B 侧区间和内位证书位于 `LinearWide/` 与 `Research/ExactPricing2400/LinearPilot/`。[冻结文件名清单](../Records/Dec04FrontierLegacyPaths.txt)保留验证器引用的精确路径。

## 一般奇完全数的理论工具

[联合对偶界与奇赋值核](GeneralTheory2400.md)集中说明适用前提、证明和现有计价器的衔接。[精确复算脚本](../Research/GeneralTheory2400/CheckBounds.py)检查特殊情形的尺寸、丰度和 Euler LTE 比较。

## $(11,6)$ 修订证明

[证明](../StudyDec02/Key11x6/Repair.md) · [验证器](../StudyDec02/Key11x6/Verify.py) · [复验回执](../StudyDec02/Key11x6/RepairReplay.json) · [当时的研究账本](../StudyDec02/Key11x6/OpenFrontier.json)。原候选和审计记录保存在同一目录。

## ProofTreeV22 与当前分片账本

[ProofTreeV22](../Research/ProofTreeV22/Readme.md) 提供搜索引擎与执行示例。[验收说明](../Research/ProofTreeV22/Acceptance.md) 给出离线复验命令和历史去重依据，[分项结果](../Research/ProofTreeV22/Results.json) 记录各条件域。PR #30 的检查点见[历史账本](../StudyDec02/Key11x16/OpenFrontier.json)。

## PR #24 研究证据

[研究报告](../Research/GeminiMorning2400/Proof.md) · [结果](../Research/GeminiMorning2400/Results.json) · [前沿](../Research/GeminiMorning2400/OpenFrontier.json) · [统一复验](../Research/GeminiMorning2400/Verify.py)。证书与前序研究依赖保留在原路径。

## PR #23 研究证据

[ClaudeOpus2400](../Research/ClaudeOpus2400/Proof.md) · [机器结果](../Research/ClaudeOpus2400/Results.json) · [研究余集](../Research/ClaudeOpus2400/OpenFrontier.json) · [统一复验](../Research/ClaudeOpus2400/Verify.py)。PR #23 的五项 CI 重放已通过，包括 $(11,48)$、账本与结构检查；研究前沿为 3037/3072 闭合、35 个开放分片、42 个剩余精确键、29 个单键片及 45 条关联。 保留所有冻结依赖与原始证书。

当前数学状态见 [CurrentStatus2400.md](CurrentStatus2400.md)。V21 为冻结搜索基线，V2 验证器与 Frontier 搜索器为候选系统。

## 主线证据与验收

- [FlashOvernight2400](../Research/FlashOvernight2400/MergeReview.md) 收录 PR #22 条件域。[研究报告](../Research/FlashOvernight2400/Report.md) · [复验入口](../Research/FlashOvernight2400/Verify.py) · [独立审计](../Research/FlashOvernight2400/V/Verification.md)。

- [Conserved2400](../Research/Conserved2400/Report.md)：PR #20 两个规范整键，[PR #20 冻结余集](../Research/Conserved2400/OpenFrontier.json)、[统一入口](../Research/Conserved2400/Verify.py)、[独立算术回执](../Research/Conserved2400/V/Audit.md)。A/C 为整键证据，B/D/E/F 与 Lead 含条件证明和共享引理，V 为核验。冻结证书路径保留。

- [JointFrontier2400](../Research/JointFrontier2400/Report.md)：完整键 $(19,432)$、割势与匿名输出、Zhu–Li 文献和软件边界、根七 Euler 指数 $\le5$。[证明](../Research/JointFrontier2400/Proof.md) · [PR #19 冻结余集](../Research/JointFrontier2400/OpenFrontier.json) · [验证入口](../Research/JointFrontier2400/Verify.py)。

- [2026-11-30 完整性与可追溯性审计](../Records/IntegrityAudit20261130.md)：冻结提交、关键证据 blob 标识、分片投影检查及待复验边界。
- [PR #17 完整键证明](../Research/UnifiedEvening2400/Proof.md)、[合并审阅](../Research/UnifiedEvening2400/MergeReview.md)、[发布测试](../Research/UnifiedEvening2400/ReleaseTests.md)与[详细剩余任务](../Research/UnifiedEvening2400/NextPlan.md)共同确定 PR #17 的证据范围。
- [Astra 证据银行](../Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/Bank/READMEBank.md)、[历史撤回](../Research/AstraFinalAfternoon2400/Overnight1116/RETRACTION.md)和[第三轮纸面审计](../Research/LiteratureBreakthrough2400/FinalAudit.md)作为归档证据保留。

## 合并证明与文档归档

- [Root19x358](../Research/Root19x358/Proof.md)：完整排除 $(19,358)$，含[算术复验](../Research/Root19x358/Check.py)、[主线余集](../Research/Root19x358/OpenFrontier.json)和[投影检查](../Research/Root19x358/CheckProjection.py)。
- [UnifiedEvening2400](../Research/UnifiedEvening2400/Readme.md)：PR #17 完整键、条件域、[历史余集](../Research/UnifiedEvening2400/OpenFrontier.json)、[投影检查](../Research/UnifiedEvening2400/CheckPublishedFrontier.py)与[复验入口](../Research/UnifiedEvening2400/Verify.py)。历史 Astra 账本保持原始字节，坐标命名与哈希固定封包暂保留。

- [LiteratureBreakthrough2400](../Research/LiteratureBreakthrough2400/ResearchReport.md)：PR #15 的第三轮理论、纸面审计和待复验清单。
- [过夜综合报告](../Research/AstraFinalAfternoon2400/Overnight2400/REPORT.md)：PR #16 的 19 条条件记录、封包、撤回及障碍；[重命名映射](../Research/AstraFinalAfternoon2400/Overnight2400/RenameMap.md)保存历史路径对应，[证据审计](../Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/Report.md)保存缺失目标清单。冻结历史账本为 867 条条件和 3 条完整键记录。

- [UnitBalance2400](../Research/UnitBalance2400/Readme.md) 与 [JointConservation2400](../Research/JointConservation2400/ResearchReport.md) 保存 PR #13、#14 纯理论成果及[合并审阅](../Research/JointConservation2400/MergeReview.md)，不改正式覆盖账本。

- [AstraFinalAfternoon2400](../Research/AstraFinalAfternoon2400/Proof.md) 保存 PR #12 的三个完整精确键、冻结条件账本、历史逐片余集和独立核验入口；[Kimi 撤回记录](../Research/KimiFrontier/November28/Retraction.md) 保存 PR #11 数学覆盖审计。

- [总证明](Proof2400.md)汇总数学推导和复验入口。[FinalNight2400](../Research/FinalNight2400/Proof.md)、[逐片余集](../Research/FinalNight2400/OpenFrontier.json)及[复验入口](../Research/FinalNight2400/Verify.py)记录 PR #10 历史冻结前沿；[Gemini 增量](../Research/GeminiFrontier/Review.md)保留冻结基线；[夜间证书索引](../Research/Night2400/README.md)保留历史快照。[晚间证明](../Research/FinalSprint/Proof.md)和[冻结账本](../Research/FinalSprint/Delta.json)给出本批的输入。[Session20261126](../Research/Session20261126/Readme.md)、[Midday](../Research/Midday/README.md)、[EveningMerge](../Research/EveningMerge/VerifyFrontier.py)及[NightMerge](../Research/NightMerge/ParallelReplay.py)保存历史批次。

- [EulerSourceIntervals](../Research/EulerSourceIntervals/VerifyEulerSourceIntervals2400.py) 保存根 3、5 的来源区间实验复验器，输入由已签入的审计重建。

- [TeichmullerValuation](../Research/TeichmullerValuation/Readme.md) 保存根 19、7、11、31、13 的 Teichmüller 赋值计价验证器、回归检查与基线审计清单。[Gemini 批次复验](../Research/TeichmullerValuation/GeminiBatchProof2400.md) 给出增量闭合证据和输出剩余分片的命令。
- [EulerOneSieve](../Research/EulerOneSieve/Readme.md) 保存 Claude 批次的实际指数证书、两套回放入口和与 Gemini 审计的重叠情况。
- [IndicatorCapacity](../Research/IndicatorCapacity/Readme.md) 保存指标容量对偶证书、候选生成器、独立复验与本轮采用的基线审计清单。
- [SupplierBatch](../Research/SupplierBatch/PerfectNumbers2400BatchReport.md)集中存放上一批验证器、证明程序、证书、审计清单和扫描工具。
- 根 31 的过夜实验目录保留含内容的日志。164 个空日志可从[整理前快照](https://github.com/stormwhip/PerfectNumbers/tree/3ad50fccfbde203c8b96aaf2007586482fcd8f85/Research/AstraFinalAfternoon2400/Overnight31Two/Logs)取回，原文件名见[历史路径映射](../Research/AstraFinalAfternoon2400/Overnight2400/RenameMap.md)。
- [旧外部结果评审](../Records/ExternalReviews/GeminiProgressReviewV5.md)归档于 `Records/ExternalReviews/`。


- [P3I00193Review](../Research/P3I00193Review/Readme.md)保存根 3 实际指数 1,162 的早期部分证明。当前全域证书见[联合来源证明](../Research/Session20261126/Joint/README.md)。

## 目录结构

```text
PerfectNumbers/
├── .github/workflows/                  # GitHub 强制约定路径
├── Documentation/                      # 当前状态、数学理论、仓库维护规范
├── Records/                            # 里程碑、历史实验、验收清单
├── References/                         # 原始论文及参考资料
├── Research/
│   ├── Conserved2400/                 # PR #20 整键、现行余集及独立核验
│   ├── JointFrontier2400/             # PR #19 冻结前沿
│   ├── Root19x358/                    # PR #18 完整键、历史余集及投影验证
│   ├── UnifiedEvening2400/            # PR #17 两个完整键、冻结余集及批量条件证书
│   ├── UnitBalance2400/               # 第一轮理论：单位守恒、回边与平方余量
│   ├── LiteratureBreakthrough2400/     # 第三轮理论、文献、验证计划
│   ├── JointConservation2400/         # 第二轮理论、联合势、共享来源及独立审阅
│   ├── AstraFinalAfternoon2400/        # PR #12 历史完整键、冻结账本、余集及复验
│   ├── KimiFrontier/                   # PR #11 撤回审计及历史记录
│   ├── FinalNight2400/                 # PR #10 证明、条件账本、余集及复验
│   ├── GeminiFrontier/                 # 冻结主线逐片余集、审阅及复验
│   ├── Night2400/                      # 冻结夜间证书、历史账本与复验
│   ├── FinalSprint/                    # 冻结晚间账本及增量证书
│   ├── Session20261126/                 # 晚间前的冻结基线及其独立复验入口
│   ├── Midday/                          # 午间历史基线与证书账本
│   ├── SupportSplit/                   # 条件支持排除与标准库复验
│   ├── P3I00193Review/                  # 待修补的候选证书审计
│   ├── Midday*/                        # 根五、来源供给、森林及支持证明包
│   ├── Nov25/、NightMerge/              # 上午及夜间历史复验
│   ├── EveningMerge/                   # 晚间历史复验
│   ├── EveningRoot3/、ThreeChainNext/   # 根 3 证书
│   ├── GapSupply2400/、RootFiveNext/    # 来源间隙与根 5 证书
│   ├── OrderSupplyNext/、EveningTree/   # 五根证书
│   ├── FermatRootValuation/             # 根 3、5 基础证书与核验器
│   ├── TeichmullerValuation/           # 历史基线（根 19、7、11、31、13 的赋值判据）
│   ├── EulerOneSieve/                  # Euler 筛证书与回放
│   ├── EulerSourceIntervals/           # Euler 来源区间复验
│   ├── IndicatorCapacity/              # 根 3、5 指标容量对偶证书与审计
│   ├── SupplierBatch/                  # 上一批来源判据证书与基线
│   ├── Session20261123/                 # 独立分片研究及实测报告
│   └── Session20261122/
│       ├── Certificates/               # 原根与替换根互素类证书（不可改变字节）
│       ├── Cpp/                        # V21 profile 和 V22–V24 历史原型
│       ├── Python/                     # 独立验证器、账本、审计器与测试
│       ├── Reports/                    # 本阶段数学/性能/集成报告
│       └── Readme.md
├── Scripts/                             # 手工运行的 WSL 脚本
├── Sources/
│   ├── Cpp/                            # V21 主线、Frontier C++、编解码与缓存
│   └── Python/                         # 正式 LP、指数清单与旧任务调度
├── Readme.md
└── Requirements.txt
```

**命名规范：** 路径名和文件主名统一采用 PascalCase（大驼峰），扩展名保持 `.cpp`、`.hpp`、`.py`、`.md`、`.yml`、`.json.gz` 等惯用小写；日期以 `SessionYYYYMMDD` 表示。GitHub 固定名称 `.github`、`workflows`、`.gitignore` 保留。执行证书复验所需的历史路径按[原路径清单](../Records/UnifiedEveningLegacyPaths.txt)保留，新文件使用统一命名。

## 核心文档

| 文档 | 作用 |
| --- | --- |
| [CurrentStatus2400.md](CurrentStatus2400.md) | **唯一当前状态摘要**与完整剩余任务 |
| [Proof2400.md](Proof2400.md) | 总证明、覆盖范围与复验 |
| [NextPlan2400.md](NextPlan2400.md) | 下一步研究与验收顺序 |
| [ResearchProblems2400.md](ResearchProblems2400.md) | 数学定义、所有待证条件及不可省略的证明义务 |
| [ValidationChecklist.md](../Records/ValidationChecklist.md) | 发布前逐项验收要求 |
| [Milestones.md](../Records/Milestones.md) | 历史证明时间线、阶段证据及验收要求 |
| [ExperimentLog.md](../Records/ExperimentLog.md) | 不可篡改的历史实验记录 |
| [独立验证集成报告](../Research/Session20261122/Reports/IndependentProofIntegration2400.md) | V2 工程规格、复现命令、缺口 |

新增研究报告：[ForcedPrimeExponentPilot2400.md](../Research/Session20261123/Reports/ForcedPrimeExponentPilot2400.md) 记录分圆同余候选筛选、整数引理、实测以及用户设备长时续跑入口。

## 正式与实验程序

| 文件 | 用途 | 当前地位 |
| --- | --- | --- |
| [ProofTreeV21.cpp](../Sources/Cpp/ProofTreeV21.cpp) | V21 因子链、路障/LP 搜索 | 冻结搜索基线 |
| [ProofCoreTestsV21.cpp](../Sources/Cpp/ProofCoreTestsV21.cpp) | V21 数值回归 | 历史质量检查 |
| [BuildIndex.cpp](../Sources/Cpp/BuildIndex.cpp) | 因子表索引构造 | 生产辅助工具 |
| [PrimeCutoffCert.cpp](../Sources/Cpp/PrimeCutoffCert.cpp) | 有限素数乘积 | 生产辅助工具 |
| [ProofTreeV21Frontier.cpp](../Sources/Cpp/ProofTreeV21Frontier.cpp) | G1 复用、可切分试验搜索 | 实验性、未形成全证书 |
| [V21FrontierCodec.hpp](../Sources/Cpp/V21FrontierCodec.hpp) | 可恢复的状态编解码 V2 | 实验性 |
| [SingleFlightFactCache.hpp](../Sources/Cpp/SingleFlightFactCache.hpp) | 同键单飞共享缓存 | 独立测试，未接入搜索 |
| [IndependentVerifierV2.py](../Research/Session20261122/Python/IndependentVerifierV2.py) | 固定根独立证书检查 | 合成/篡改测试、未验完全部根 |
| [DirectRootClosures2400.py](../Research/Session20261122/Python/DirectRootClosures2400.py) | 一节点整数矛盾证书生成器 | 新增强制素数穷举后共 1,448 项候选独立叶 |
| [ForcedPrimeExponentClosure2400.py](../Research/Session20261122/Python/ForcedPrimeExponentClosure2400.py) | 同余类单素数扫描 + 逐指数确切整数验证 + 断点恢复 | P3_I00368 新证书；本地验证与搜索已完成 |
| [AuditDirectRoot2400.py](../Research/Session20261122/Python/AuditDirectRoot2400.py) | 3,072 项全量清单的直接证书独立审计 | 当前预期接受 1,448，剩余 1,624；完整 CI 尚待运行 |
| [RootOrderDirectClosureDP.py](../Research/Session20261122/Python/RootOrderDirectClosureDP.py) | 256 状态 DP 与 40,320 次排列对照 | 原根集最优 1,397 项直接闭合 |
| [SigmaPrecheck.hpp](../Sources/Cpp/SigmaPrecheck.hpp) | 精确 64 位模因子和预筛（G2） | 恢复丢失头文件；本地 GMP 36,100 组对照 |
| [SigmaPrecheckTests.cpp](../Sources/Cpp/SigmaPrecheckTests.cpp) | 精确预筛 C++ 差分回归 | 已加入手动 CI |
| [FrontierLedgerV2.py](../Research/Session20261122/Python/FrontierLedgerV2.py) | SQLite 任务、租约与分裂证据 | 故障注入测试 |
| [FrontierWorkerDriver.py](../Research/Session20261122/Python/FrontierWorkerDriver.py) | C++ 与 SQLite 调度接口 | 部分桥接 |
| [AuditRunner2400.py](../Research/Session20261122/Python/AuditRunner2400.py) | 原根 3072 项只读验收 | 真实证书尚未填满 |
| [Run2400Scheduler.py](../Sources/Python/Run2400Scheduler.py) | 旧 V21 顶层任务调度 | 保留用于复现 |
| [Run72hWSL.sh](../Scripts/Run72hWSL.sh) | 手工启停与数据准备 | 只有显式 `run` 才启动长任务 |

## 其他归档

- [研究索引](../Research/Session20261122/Readme.md)：V22–V24、路障、数值 LP、互素证书及新模块。
- `Research/Session20261122/Certificates/` 两个 `.json.gz` 为证书工件，迁移保持 Git blob SHA 原值。
- 活跃 C++ 目录保留 V21。V16、V18–V20 与十五素数探针可从[整理前快照](https://github.com/stormwhip/PerfectNumbers/tree/26cb81d5c95a6d6505b54b3ef78fd52edf920f9d)复现。V22–V24 位于 `Research/Session20261122/Cpp/`。
- `.github/workflows/` 已按现有约定命名，手工大型任务不因整理而自动触发。
- `Build/`、`Run2400Results/` 与大型分解数据库不纳入源码版本库。
- 旧 `Research/2026-11-22/` 已迁移为 `Research/Session20261122/`。外部 Gemini 分支合并前须按本文件重定向路径。

## 运行依赖与输入

| 用途 | 依赖与输入 |
|---|---|
| 晚间完整指数复验 | Python 3.11+、标准库及支持 `unsigned __int128` 的 C++17 编译器。运行[增量验证器](../Research/FinalSprint/Verify.py)重建森林、范围筛、来源分支与逐片投影。 |
| V21 原生搜索 | C++17、GMP/GMPXX、OpenMP。索引构建另需 zlib。 |
| 历史 LP 与候选搜索 | [Requirements.txt](../Requirements.txt) 列出 NumPy、SciPy、SymPy、mpmath；个别发现器另用 python-flint 或 PARI。 |
| 全库长时搜索 | [data-v1](https://github.com/stormwhip/PerfectNumbers/releases/tag/data-v1) 提供历史因子库；[运行脚本](../Scripts/Run72hWSL.sh)校验输入摘要。 |

历史发现器的可选依赖按调用分支区分。`Midday/SeedScan.py`、`Nov25/Boost/Search.py` 与 `Nov25/Seven/Search.py` 读取本地 `NightCache` 的 `facts` 模块。`NightThree/Joint.py` 的可选分支调用 `SourcePhi` 与 `Finance`，`MiddaySupply/Joint.py` 的可选平方核分支调用 `SquareWitness`。`IntervalCertificate61.py` 的实验性 `return_euler_options` 分支调用 `EulerDualBounds`。这些模块未随当前 Git 树分发。登记证书使用下文的标准库复验入口。

按职责读取对应入口。[午间证书](../Research/Midday/README.md)说明证书登记、独立投影及全量重放。[SupportSplit](../Research/SupportSplit/Readme.md)绑定同一账本，单独验证条件证据。

## 可重复检查

- [RepositoryStructureChecks.py](../Sources/Python/RepositoryStructureChecks.py) 用 Git 已追踪文件清单核验 PascalCase 命名、旧目录消失以及 Markdown 相对文件链接。
- [.github/workflows/RepositoryIntegrity.yml](../.github/workflows/RepositoryIntegrity.yml) 在相关路径推送时或手动运行独立验证器、账本与 C++ 编解码/缓存轻量回归；无长时大规模计算。

在仓库根目录运行：

```sh
python3 Sources/Python/RepositoryStructureChecks.py
```

## 维护规则

1. 更新当前理论状态时修改 `CurrentStatus2400.md` 和总证明；实验事实仅写入 `ExperimentLog.md` 并附 commit、参数和日志。
2. 成功编译、搜索器输出 `PROVEN`、独立验证器返回 `TREE_ACCEPTED` 和最终 `UNCONDITIONALLY_VERIFIED` 必须分开记录。
3. 历史报告保留当时数据和结论，上方统一增加当前状态入口。
4. 没有显式许可不运行付费 API 或启动长时间付费云资源。

`Research/GeminiFrontier/` 内的 `FollowupProof.md`、`FollowupResults.json`、`FollowupSubmitted.py` 是后续原件；`VerifyT10.py` 是经补齐的条件证书，默认由现行 `Verify.py` 调用，原件中的全键统计仅为历史候选，不重复登记。
