# Checkpoint · FlashOvernight2400（滚动）

## 冻结基线
- 仓库 stormwhip/PerfectNumbers，main 冻结 SHA `4793cb5a3b215cb25e11f051a7e8c4a1281b7575`（PR #21 合并后）。
- 研究分支 `research/flash-overnight-2400`（已推送 origin；不合并 main）。工作目录 `Research/FlashOvernight2400/`。

## 账本
- 基线（未变）：3072 分片、3037 闭合、35 开放、43 键、28 单键片、46 关联；`INCOMPLETE_FRONTIER`。
- 本轮新增完整键：**0**（截至 21:50）。新闭片：**0**。
- `Ledger.py`：从冻结账本+新完整键精确重建新账本（no-op 逐字段复现；空 delta 验证通过）。

## 本轮条件域进展（截至 21:50）
| 对象 | 进展 | 状态 | 证书/路径 |
|---|---|---|---|
| (19,46) q^6 | 57 无条件余格 → **48**（新闭 9 格：(2,14),(2,26),(8,4),(8,6),(8,8),(8,10),(8,16),(8,18)；靠 φ_d(A6)/φ_d(Dp) 残块新认证素根 44–50 bit） | VERIFIED_CONDITIONAL（待 VerifyBatch + V） | Batch/certs/cert46_q6_cells.json |
| (19,30) | 214 格：4 → **18 格闭**（新 14 格；Euler-位置分支平方补齐 + 每格 Compose.Forest 见证增长），余 196（最近缺口 19–117 bit） | VERIFIED_CONDITIONAL（待 Verify1930 + V） | Keys1930/（Forest.json, Growth.json） |
| (31,268) 高次双正 | 1/12 层 25/2/1 → **1/10 层 15/1/1**（+1/11 层 19/2/1；f=10 余格 ⊆ f=11 余格，交集 15/1/1） | VERIFIED_CONDITIONAL（1/10 双算法互核 CANDIDATE 工具；1/11 纯精确枚举） | Theory/certs/Capacity10/11.json |
| (31,268) 单轴 | 五次 i≤14→11、j≤6→5；九次新增排 i=12,13,14 与 j=5,6 | VERIFIED_CONDITIONAL | Theory/certs/AxisReserve10.json |
| 通用引理 | 粗糙块平方补齐批量引理：43 键 **28/43 floor 严格提高**（冻结 27/44），最大 +21（(19,32)），0 键闭合 | PROVED_GENERAL_LEMMA（条件实例） | Theory/{Theory.md,Scan2.py,certs/Scan2.json} |
| (11,48) | 首值 12/16 的森林重根推进，f=16,h=46 floor 2528>B；35 格批量评估中 | 进行中 | Keys11/ |
| (7,12) | 59 余父前缀森林增长筛选中（floor 约 1500–2100，需 2400） | 进行中 | 712/ |

## 基线验证
- `Research/DualKeyBreakthrough2400/Verify.py`（fast）：全部 PASS（日志 `baseline_verify_fast.log`）。
- `V/Verify.py --full`：**全链独立重放跑动中**（日志 `baseline_verify_Vfull.log`，已过 Frozen/SevenCheck/EulerCheck/Head/Power/Join/Domain31/…/Split 阶段）。
- `Theory/VerifyTheory.py`：exit 0（作者回放；Part A/B/C）。

## 子智能体（8 并发上限）
- seven-twelve（712/，7,12）；batch-keys（Batch/，19,46 →13,6）；theory-31（Theory/，引理+31,268）；
- verify-v（V/，独立核验）；keys-312（Keys312/，31,2 等）；keys-1930（Keys1930/，19,30 等）；
- keys-3（Keys3/，3,6/3,12/3,856）；keys-11（Keys11/，根 11）。
- 待启动（slot 空出后）：keys-7low（7,16/7,18/7,4/7,6/7,10/7,24…）、keys-13（13,2/4/6/8/612/618）。

## 下一项操作
- 收 B/keys-1930/keys-11 证书并跑各自验证器；verify-v 独立复核；更新本页与 Report。
- slot 空出后启动 keys-7low / keys-13。
- 最终：`Ledger.py --write` 生成 OpenFrontier.json；`Results.json` + `Verify.py`；PR（不合并）。
