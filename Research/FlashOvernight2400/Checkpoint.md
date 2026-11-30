# Checkpoint · FlashOvernight2400（终版）

## 基线 / 分支
- main 冻结 SHA `4793cb5a3b215cb25e11f051a7e8c4a1281b7575`（本轮开始时最新 main）。
- 分支 `research/flash-overnight-2400`（已推送 origin；**PR #22** 已开，不合并 main）。
- 目录 `Research/FlashOvernight2400/`；冻结历史零改动。

## 账本（未变）
- 3072 分片：**3037 闭合、35 开放、43 键、28 单键片、46 关联**；`INCOMPLETE_FRONTIER`。
- **本轮新增完整键：0；新增闭片：0。** `OpenFrontier.json` 与冻结账本一致（`Ledger.py` 独立重建，空 delta 逐字段相同）。

## 本轮成果一览（全部 VERIFIED_CONDITIONAL / 引理实例，不可跨层相加）
- **(19,30)**：214 精确活格 **4 → 37 闭、余 177**（Euler-位置分支平方补齐 + 每格见证驱动森林）；`Keys1930/Verify1930.py` exit 0；V 独立核 24 格版本 PASS。
- **(19,46)**：$q^6$ 无条件 **57 → 45**（闭 12，新根 + 3 条 ECPP）；$q^{10}$ $\alpha\ge5$ 排 **974/1534**、余 560；`Batch/VerifyBatch.py` 全量 exit 0（A–D）；V 独立重建 12 格 PASS。
- **(31,268)**：高次双正 1/12 $25/2/1$ → **1/10 $15/1/1$**（1/11 $19/2/1$；交集 15/1/1）；单轴 五次 $i\le11,j\le5$；`Theory/VerifyTheory.py` exit 0（1106 s）；V 独立核 PASS（1/10 的 CANDIDATE 核边界已注）。
- **(3,856)**：E3/外 Euler/α=1/$m\le1001$ 声明窗**全排**：**214 个不同素**幸存者、**131478 个不同残类**；`Keys3/Verify3.py`（22 s）与 `--full`（5m34s）PASS；V 独立核 PASS（发现并已修正 215→214、131484→131478 两处计数缺陷）。
- **(7,12)**：59 余父中新增 **11 个精确子格**（含 $10^{2433}$）；`712/Verify712.py` PASS；V 独立复算进行中。
- **(7,18)**：首值 $h=8$ 排除（forest/exact_leaf 8103 bit，floor 2438），余 12 首值；`Keys7low/Verify7low.py` PASS。
- **(31,2)**：962 格独立重建；新闭 3 格（$h=192$）；余 579；`Keys312/Verify312.py` PASS。
- **根 13**：新闭 **25 个首层纤维**（(13,6) 5、(13,8) 20，双递推 >$10^{2400}$）；`Keys13/Verify13.py` PASS（1.2 s）。
- **(11,48)**：35 格已证 **31**、余 4（floor 2173–2361）；`Verify11.py` 收尾中；若 35/35 → `PROVED_FULL_KEY`（共片 +0 闭片）。
- **通用引理**：粗糙块平方补齐批量引理（43 键 28/43 floor 提高，最大 +21，0 闭合）；`Theory/VerifyTheory.py` + V 独立逐字段复算 PASS。

## 独立核验
- `V/Verify.py --full`（冻结基线全链）**exit 0**，日志 `baseline_verify_Vfull.log`。
- `V/Verification.md` + `V/VerifyAll.py`：独立重建账本、引理 I 43 键、1/10–1/11 窗口/余集、(19,30)、(19,46) 12 格、(3,856) 全量、VerifyTheory 双跑 均 PASS；发现 2 处计数/脚本缺陷（已由作者修正）。
- 统一入口：`python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Verify.py`（fast，实跑 PASS：ledger + 712 + Batch fast + 1930 + Keys3 + 312）。

## 复现 / 交付
- `Verify.py`（fast/--full）、`Results.json`（逐键数字＋Verifiers）、`OpenFrontier.json`、`Report.md`、`Proof.md`、`PR_BODY.md`、`Ledger.py`。
- 子目录：`712/`、`Batch/`、`Theory/`、`Keys1930/`、`Keys3/`、`Keys11/`、`Keys312/`、`Keys13/`、`Keys7low/`、`V/`（各含 Summary.json / Proof.md / VerifyX.py / certs/）。

## 剩余障碍（下一轮）
1. (19,46) 余 45 格卡在 φ13(A6) 841b / φ17(A6) 1128b / φ19(D) 903b 等不可分解残块 → 定向 ECM+ECPP。
2. (19,30) 余 177 格：最近缺口 79–152 bit；共享 C18(2276b) 300s ECM 无因子；小 h 格 base 过小。
3. (31,268)：1/9 层需 CANDIDATE 解析核独立签字或更快精确枚举；单轴/原点未闭。
4. (7,12)：匿名块 σ(T²)/(3L) 784b、σ(Q^42)/(43·173) 1412b 未分解；42,2,0 缺 3 支 21 值未攻下。
5. (11,48) 余 4 格 + (11,16)/(11,18)/(11,4) 需新大分解/联合供给引理。
6. (7,18) 余 12 首值：8 个 h 的 D 大合数余因子未分解。
