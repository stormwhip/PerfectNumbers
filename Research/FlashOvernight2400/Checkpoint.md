# Checkpoint · FlashOvernight2400

## 冻结基线
- 仓库 stormwhip/PerfectNumbers，main 冻结 SHA `4793cb5a3b215cb25e11f051a7e8c4a1281b7575`（PR #21 合并后）。
- 研究分支 `research/flash-overnight-2400`（已推送 origin，未合并 main）。
- 工作目录 `Research/FlashOvernight2400/`。冻结历史证书/程序只读。

## 当前账本（基线，未变）
- 3072 分片：3037 闭合、35 开放；43 键；28 单键开放片；46 片-键关联；`INCOMPLETE_FRONTIER`。
- 本轮新增完整键：0（截至 21:17）。
- `Ledger.py` 可从冻结账本 + 新完整键精确重建新账本（no-op 与冻结账本逐字段一致；`7,12` 演示：3038/3072、+`P7_I00005`）。
- 基线自带验证链已跑通：`Research/DualKeyBreakthrough2400/Verify.py`（fast）全部 PASS；`V/Verify.py --full` 在跑（日志 `baseline_verify_Vfull.log`）。

## 本轮分工
- A `seven-twelve`：(7,12) 整键（59 余父前缀，7/29/3/20）→ 写 `712/`。
- B `batch-keys`：(19,46) q^6 的 57 无条件余格（5 格差 7–26 位十进制）+ (13,6) 35 首值 → 写 `Batch/`。
- C `theory-31`：通用理论（CORE-REFLUX/平方补齐批量）+ (31,268) 1/12 保留层之后（25 高次双正格、单轴、原点）→ 写 `Theory/`。
- lead：账本/验证/集成、独立侦察（(7,12) 59 行 base 位长；`(7,18)` 13 余首值侦察，见 `Lead718Progress.md`）。

## Lead 独立侦察结论（已落盘）
1. `(7,12)` 59 余父前缀 base 位长 2123–5424，距 7973 bit 缺口 2548–5849（`LeadRecon712.py`）；纯尺寸不够，必须新真枢轴森林/分割。
2. `(7,18)` 余首值 13 个（Low18 重放 + Gemini h=66）：base 228–4937 bit，缺口 2363–7745；全局供体边复用把 h=2 的 exact_leaf 界从 825 提到 4731 bit 但仍不足；且**界对加边不单调**（Euler 优惠 a/b 比可下降）——需要定向新因子或 Split 固定 Euler。

## 当前待证任务
1. (7,12) 59 余父前缀；2. (19,46) 57 余格；3. (31,268) 25 高次双正 + 单轴 20 + 原点 1；4. 通用引理证书。

## 下一项操作
- 等 A/B/C 首个里程碑；跑各自 Verify；用 `Verify.py --full` 集成；更新本 Checkpoint；`Ledger.py --write` 生成新 OpenFrontier。
- 汇总进 `Report.md` / `Proof.md` / `Results.json`；推送分支并开 PR（不合并）。
