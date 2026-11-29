# PerfectNumbers

[打开证明进度看板](https://stormwhip.github.io/PerfectNumbers/) · [看板数据与发布说明](Dashboard/Readme.md)

目标定理为：对每个奇完全数 $N$，均有 $N>10^{2400}$。

## 当前状态

**`INCOMPLETE_FRONTIER`**（2026-11-29，PR #11–#16 已合并）。目标下界尚未证明。

| 规范分片 | 已闭合 | 开放 | 开放精确键 | 单键开放分片 |
|---:|---:|---:|---:|---:|
| 3072 | 3031 | 41 | 50 | 33 |

现行[逐片余集](Research/AstraFinalAfternoon2400/OpenFrontier.json)与[活动账本](Research/AstraFinalAfternoon2400/Results.json)为统计依据。活动账本共 870 条，其中 867 条条件记录、3 条完整键记录；本轮仅新增 19 条条件记录，完整键与闭片增量均为零。

## 研究成果与证据索引

| 研究 | 内容与验收范围 |
|---|---|
| [完整键证明](Research/AstraFinalAfternoon2400/Proof.md) | PR #12 完整排除三键，清空两个分片 |
| [第一轮理论](Research/UnitBalance2400/Readme.md) · [第二轮理论](Research/JointConservation2400/ResearchReport.md) | 单位守恒、联合赋值与共享来源 |
| [第三轮理论（PR #15）](Research/LiteratureBreakthrough2400/ResearchReport.md) · [纸面审计](Research/LiteratureBreakthrough2400/FinalAudit.md) | 小高底见证集、三高归约、内部返流；部分算术仍待冷重放 |
| [过夜研究（PR #16）](Research/AstraFinalAfternoon2400/Overnight2400/REPORT.md) | (7,34) 排除 11/21 首纤维；(31,268)、(3,856)、(19,222)、(11,16)、(19,46) 局部结果 |
| [证据审计](Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/Report.md) · [因子库](Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/Bank/READMEBank.md) | 历史缺失引用、因子库与复现障碍；Check31Masks.py 已补入 |
| [撤回记录](Research/KimiFrontier/November28/Retraction.md) · [(11,16) 撤回](Research/AstraFinalAfternoon2400/Overnight1116/RETRACTION.md) | 保存失效论证及修正范围 |

本次合并独立比较两份 JSON 账本：原有 851 条保持不变，新增 19 条均为条件结果，且其证明、证书、验证器、审阅文件均出现在 PR #16 变更清单中；逐片余集除条件计数外完全不变。算术验收沿用提交附带的独立审计回执；本次合并未运行完整冷重放。

| 文档 | 内容 |
|---|---|
| [Proof2400](Documentation/Proof2400.md) | 数学推导、已证范围与证书索引 |
| [CurrentStatus2400](Documentation/CurrentStatus2400.md) | 当前逐根统计与证据等级 |
| [ResearchProblems2400](Documentation/ResearchProblems2400.md) · [NextPlan2400](Documentation/NextPlan2400.md) | 待证命题与工作顺序 |
| [RepositoryMap](Documentation/RepositoryMap.md) | 目录、依赖与复验入口 |
| [Milestones](Records/Milestones.md) · [ExperimentLog](Records/ExperimentLog.md) | 版本进度与实验记录 |

## 独立复验

冻结基线记录的 Astra 缺失入口已修复。可单独复验：`python -I -S -B Research/AstraFinalAfternoon2400/Verify.py root31-two-joint-independent root31-x2-first400-independent`。匿名 Euler 掩码的独立回放与适用范围见[审计回执](Research/AstraFinalAfternoon2400/Audit/Root31EulerReceipt.md)。

在仓库根目录使用 Python 3.11+，保留断言。依次检查目录和链接、晚间冻结账本、夜间增量的精确算术及逐片投影。

```sh
python Sources/Python/RepositoryStructureChecks.py
python -I -S -B Sources/Python/FinalSprintLedgerChecks.py
python -I -S -B -X int_max_str_digits=0 Research/Night2400/Replay.py
python -I -S -B -X int_max_str_digits=0 Research/GeminiFrontier/Verify.py
python -I -S -B -X int_max_str_digits=0 Research/FinalNight2400/Verify.py
python -I -S -B Research/FinalNight2400/Project.py
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Verify.py
python -I -S -B Research/AstraFinalAfternoon2400/Audit/ProjectionAudit.py --accepted-full 7,438 --accepted-full 31,6 --accepted-full 7,48
```

夜间命令重放历史 13 个完整指数；仅核对其投影可附加 `--projection-only`。Gemini 默认入口重放 Gemini 已验收的算术、历史 45/46 枢轴证书、C10 条件证书及现行投影。FinalNight2400/Verify.py 重放本轮依赖，Project.py 仅复算投影。Astra 入口按清单复验本轮证书，独立投影入口只认证逐片集合差；完整算术冷重放与全局验收的区别见[验证说明](Research/FinalNight2400/Validation.md)。两项旧候选条件证明未登记。11 月 28 日 Gemini 补充包经数学审阅与联合阶补证，接受 143 个局部子域排除，未新增完整键或闭片：[审阅](Research/GeminiFrontier/November28/Review.md) · [条件账本](Research/GeminiFrontier/November28/Results.json)。局部复验：`python -I -S -B -X int_max_str_digits=0 Research/GeminiFrontier/November28/ReviewVerify.py`。[晚间 18 个指数的复验](Research/FinalSprint/Proof.md)及[历史复验顺序](Documentation/Proof2400.md#历史复验命令)另列。V21 长时实验使用 [Linux/WSL2 脚本](Scripts/Run72hWSL.sh)。
