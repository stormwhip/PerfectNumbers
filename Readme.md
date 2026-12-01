# PerfectNumbers

## Gemini 应用修订与条件域复验

[修订证明和证书](Research/GeminiAppRevision20261201/Proof.md)及[独立复验记录](Research/GeminiAppRevision20261201/IndependentReview.md)已归档。仓库模式复验通过 `(7,12)` 父前缀 `42,10,96` 和 `42,10,48` 的新增条件证书；完整父前缀闭合依赖 PR #24 既有余集与证书。修订版一般定理及其应用仍有数学审阅义务；本轮未新增完整键或闭合分片。

## Gemini 应用研究补充（待核验）

已保存新提交的[原始报告](Research/GeminiApp20261201/OriginalProof.md)、[验证程序](Research/GeminiApp20261201/OriginalVerify.py)与[初步审阅](Research/GeminiApp20261201/Review.md)。其中条件分支和通用定理尚待独立复验，本次不改变整键或分片状态。

## 2026-12-01 研究基线（PR #24）

PR #24 已合并，新增整键与闭片均为 0。$(11,6)$ 的精确纤维余 41/98；$(7,12)$ 余 55 个父前缀、176 个子格。$(31,268)$ 的 1/9 层及 $Q<10^{586}$ 的条件推进见研究包。全量复验按研究包入口执行，数学审计仍需继续。

[研究报告](Research/GeminiMorning2400/Proof.md) · [前沿](Research/GeminiMorning2400/OpenFrontier.json) · [复验入口](Research/GeminiMorning2400/Verify.py)

## PR #23 历史检查点

PR #23 的五项 CI 重放已通过，包括 $(11,48)$、账本与结构检查；研究前沿为 3037/3072 闭合、35 个开放分片、42 个剩余精确键、29 个单键片及 45 条关联。

[最新研究账本](Research/ClaudeOpus2400/OpenFrontier.json) · [证明](Research/ClaudeOpus2400/Proof.md) · [独立复验](https://github.com/stormwhip/PerfectNumbers/actions/runs/46538364187)。下方 2026-11-30 状态为历史基线。

[打开证明进度看板](https://stormwhip.github.io/PerfectNumbers/) · [看板数据与发布说明](Dashboard/Readme.md)

目标定理为：对每个奇完全数 $N$，均有 $N>10^{2400}$。

## 当前状态

**`INCOMPLETE_FRONTIER`**（2026-12-01）。目标下界尚未证明。

| 规范分片 | 已闭合 | 开放 | 开放精确键 | 单键开放分片 |
|---:|---:|---:|---:|---:|
| 3072 | 3037 | 35 | 42 | 29 |

PR #21 完整排除 $(7,34)$；该键涉及的两片仍有其他待证键。[PR #22 历史逐片余集](Research/FlashOvernight2400/OpenFrontier.json)保留 35 个开放分片。PR #22 推进条件域，整键与闭片增量均为零。详见[合并审阅](Research/FlashOvernight2400/MergeReview.md)。

规范 [(7,906)](Research/Conserved2400/A/Full.md) 和 [(7,486)](Research/Conserved2400/C/CompleteProof.md) 的完整证明分别清空 `P7_I00154` 和 `P7_I00092`；见[PR #20 冻结余集](Research/Conserved2400/OpenFrontier.json)。本轮的[联合供给研究](Research/Conserved2400/Report.md)、[分域统计](Research/Conserved2400/Results.json)与[独立验收](Research/Conserved2400/V/Audit.md)单列条件域进展，不据局部排除改写分片数。

[PR #19 的整键证明](Research/JointFrontier2400/Agents/A/Proof.md)完整排除 $(19,432)$，闭合 `P19_I00082`；当时的统计见[PR #19 逐片余集](Research/JointFrontier2400/OpenFrontier.json)。[联合研究报告](Research/JointFrontier2400/Report.md)列出条件结果及独立审阅。此前[根十九 358 证明](Research/Root19x358/Proof.md)完整排除 $(19,358)$，闭合 `P19_I00070`。PR #17 完整排除 $(19,222),(19,276)$，各清空一片；历史 867 条条件记录与 3 条完整键记录保留于[冻结账本](Research/AstraFinalAfternoon2400/Results.json)，新条件按独立作用域登记。

## 项目文档与证据

研究轮次、证书路径与复验入口统一由[仓库目录与证据索引](Documentation/RepositoryMap.md)管理；[2026-11-30 完整性审计](Records/IntegrityAudit20261130.md)固定历史账本及关键证据的 Git blob 标识，记录独立投影检查范围。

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
python -I -S -B Research/Conserved2400/Projection.py
python -I -S -B Research/Conserved2400/Verify.py
python -I -S -B Research/Root19x358/CheckProjection.py
python -I -S -B Research/UnifiedEvening2400/Verify.py ledger negative
python -I -S -B Sources/Python/FinalSprintLedgerChecks.py
python -I -S -B -X int_max_str_digits=0 Research/Night2400/Replay.py
python -I -S -B -X int_max_str_digits=0 Research/GeminiFrontier/Verify.py
python -I -S -B -X int_max_str_digits=0 Research/FinalNight2400/Verify.py
python -I -S -B Research/FinalNight2400/Project.py
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Verify.py
python -I -S -B Research/AstraFinalAfternoon2400/Audit/ProjectionAudit.py --accepted-full 7,438 --accepted-full 31,6 --accepted-full 7,48
```

Conserved2400 默认入口只核对投影与末两格；完整新算术用 `--full`，历史母域用 `--cold`，V 算法用 `--independent`。本次合并核验见[实验日志](Records/ExperimentLog.md)。夜间命令重放历史 13 个完整指数；仅核对其投影可附加 `--projection-only`。Gemini 默认入口重放 Gemini 已验收的算术、历史 45/46 枢轴证书、C10 条件证书及现行投影。FinalNight2400/Verify.py 重放本轮依赖，Project.py 仅复算投影。Astra 入口按清单复验本轮证书，独立投影入口只认证逐片集合差；完整算术冷重放与全局验收的区别见[验证说明](Research/FinalNight2400/Validation.md)。两项旧候选条件证明未登记。11 月 28 日 Gemini 补充包经数学审阅与联合阶补证，接受 143 个局部子域排除，未新增完整键或闭片：[审阅](Research/GeminiFrontier/November28/Review.md) · [条件账本](Research/GeminiFrontier/November28/Results.json)。局部复验：`python -I -S -B -X int_max_str_digits=0 Research/GeminiFrontier/November28/ReviewVerify.py`。[晚间 18 个指数的复验](Research/FinalSprint/Proof.md)及[历史复验顺序](Documentation/Proof2400.md#历史复验命令)另列。V21 长时实验使用 [Linux/WSL2 脚本](Scripts/Run72hWSL.sh)。

$(19,358)$ 的完整算术入口为 `python -I -S -B Research/Root19x358/Check.py`。

PR #17 两个完整键的算术入口：`python -I -S -B Research/UnifiedEvening2400/Verify.py full19 full276`。保留冻结历史；结构检查的命名冲突及冷重放范围见[发布测试](Research/UnifiedEvening2400/ReleaseTests.md)。
