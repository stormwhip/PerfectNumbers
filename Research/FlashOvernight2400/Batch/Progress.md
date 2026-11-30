# Progress · FlashOvernight Batch（2026-11-30，基线 4793cb5a）

## 状态
- 全局仍 `INCOMPLETE_FRONTIER`：3037/3072 片闭合、35 开放、43 键、28 单键片、46 关联；**无新整键、无新闭片**。
- 42 键动态排序完成：`Ranking.md` / `Ranking.json`（每键残域计数+来源路径+bit 缺口+可清片+复用度）。
- **(19,46) q^6：57 → 45 开放格，新闭 12 格（无条件）**：
  (2,14)(2,26)(4,8)(6,8)(8,4)(8,6)(8,8)(8,10)(8,16)(8,18)(16,8)(18,8)，下界 2401–2678 floor。
  证书 `certs/cert46_q6_closed.json`（含 3 条 ECPP 链）。
- **(19,46) q^10 α≥5 价格层补完（条件层）**：1534 格中 **974 格排、余 560 格**；证书 `certs/price10_cells.json`。
- 方法：把 φ_d(A6)/φ_d(D) 残块的新素因子作为单所有者森林根（净增益 ≥ r^3）；>2^64 用 EcppGen 出链、<2^64 确定性 MR。
- 负结果：T6（313 位）、φ13(A6)/φ17(A6)/φ19(D) 等残块未分解，故 (16,16)/(10,2) 等 45 格保持开放；不得把 sympy factorint(limit) 的剩余合数当素因子。

## 验证
- `python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Batch/VerifyBatch.py`（全量：A 账本 / B Ranking 来源 / C 12 闭格 / D 974 价格格）
- `... VerifyBatch.py --skip-price`（秒级，只跑 A–C；verify-v 已用此段 PASS）
- 失败即非零退出；`Summary.json` 有一行口径说明。

## 未做 / 下一步
- 45 个 q^6 余格：优先对 φ_17(A6)（1128 bit）、φ_19(D)（903 bit）、φ_11(D)、φ_17(D) 等残块做 >10^7 分解；每得一个 ≡3 mod4 新根即可 +90–150 bit。
- (13,6)（35 首值、A=5229043）按 lead 分工为次线，本批未动。
- 未改冻结文件、未 commit；下一步交 lead 统一提交。
