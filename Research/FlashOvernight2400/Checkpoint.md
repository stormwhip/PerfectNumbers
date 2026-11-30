# Checkpoint · FlashOvernight2400（滚动，22:15）

## 冻结基线 / 分支
- main 冻结 SHA `4793cb5a3b215cb25e11f051a7e8c4a1281b7575`；分支 `research/flash-overnight-2400`（已推送 origin；不合并 main）。
- 目录 `Research/FlashOvernight2400/`；冻结历史只读。

## 账本（未变）
- 3072 分片：3037 闭合、35 开放、43 键、28 单键片、46 关联；`INCOMPLETE_FRONTIER`。
- 本轮新增完整键：**0**；新增闭片：**0**（截至 22:15）。
- `Ledger.py` no-op 与冻结账本逐字段一致；`OpenFrontier.json` 已由 `Ledger.py --write` 生成（本目录）。

## 本轮成果（截至 22:15）
### 完整键
- **(11,48)** 进行中：35 格已闭 18（f=12 9 格、f=16 8 格闭）；keys-11 正批生长余 17。若 35/35 → `PROVED_FULL_KEY`（与 (11,6) 共片，+0 闭片）。
### 条件域
| 对象 | 进展 | 独立核验 |
|---|---|---|
| (19,46) q^6 | 57→**45**（闭 12：(2,14),(2,26),(4,8),(6,8),(8,4),(8,6),(8,8),(8,10),(8,16),(8,18),(16,8),(18,8)）；新根来自 φ_d 块 + 3 条 ECPP（209/261/311 bit）；作者 VerifyBatch A-C PASS | V 待核 |
| (19,46) q^10 α≥5 | 1534 格：排 **974**、余 560（条件层，不与 q^6 相加） | 作者回放（--full 价格层） |
| (19,30) | 214 格：4→**18 闭**、余 196；最近缺口 18_90=**1 bit**、12_138/18_92=19 bit；作者 Verify1930 exit 0（0.8s） | **V 独立 PASS（18 闭/196 余/覆盖无缺口）** |
| (31,268) 高次双正 | 1/12=25/2/1 → **1/10=15/1/1**、1/11=19/2/1，同时成立取交集 **15/1/1** | V 独立 PASS 窗口/余集（1/10 依赖 CANDIDATE 双解析核，已注边界） |
| (31,268) 单轴 | 五次 i≤14→11, j≤6→5；九次新排 i=12,13,14, j=5,6 | 作者回放 PASS |
| (7,12) | 59 父前缀未见整父闭；已闭 exact cells 5（accepted_*.json：42,2,36|58=10^2433、12,2,66|12、12,2,78|12、42,2,70|18、42,10,70|18）；批跑中 | 作者 Verify712 PASS（1 格时；已修 lead 报的 results 未 append bug） |
| (3,856) | E3/外 Euler/α=1/m≤1001 声明窗**全排**：215 素幸存者(1 required+214 optional)全部无发射者/超界；131484 残类 | 作者 Verify3 PASS(22s)/--full PASS(5m34s) | 
| (3,6)/(3,12) | 精确余域重建（B102/108 余 56+13/6；A/B/C floor 1709/1809/1693 等），均 NON_CLOSED | 作者 Verify3 PASS |
| (31,2) | 12 首值/962 二级格重建与冻结一致；582 余格；10 首未闭，最近 4 格差 22–74 位十进制；172/280 由既有森林闭 | 进行中 |
| 引理 I | 粗糙块平方补齐批量引理：43 键 28/43 floor 提高（max +21 (19,32)），0 闭合 | **V 独立 PASS（逐字段）** |

## 基线验证
- `DualKeyBreakthrough2400/Verify.py`（fast）PASS；`V/Verify.py --full` **exit 0**（41KB 日志 `baseline_verify_Vfull.log`；699/699 graft·split·nested·fourth、reserve 16/12、轴等全重放通过，结语 "No shard emptied"）。

## 产出结构（当前）
- 顶层：`Report.md`（待终稿）、`Proof.md`（待写）、`Results.json`、`OpenFrontier.json`、`Verify.py`、`Ledger.py`、`Checkpoint.md`、`PR_BODY.md`。
- `712/`（7,12）；`Batch/`（19,46）；`Theory/`（引理 I + 31,268）；`Keys1930/`、`Keys3/`、`Keys11/`、`Keys312/`、`V/`。
- 每个成果目录含 Summary.json / Proof.md / VerifyX.py / certs/。

## 下一步
- keys-11: 争取 (11,48) 35/35 → 完整键；keys-1930: 继续压 196 格（18_90 差 1 bit）；keys-312: (31,2) 新根；A: (7,12) 批闭合更多格。
- keys-3 收尾后接 (7,18) 13 余首值（→ 若全闭 +1 闭片）。
- verify-v：核 Keys3 / Keys11 / Keys1930 最新版；完成 Verification.md + VerifyAll.py。
- 终局：Report/Proof/Results/Verify 定稿；PR（不合并）。
