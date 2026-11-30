# Keys7low 进度日志（子智能体 keys-3；根 7 键 (7,18)）

工作目录 `Research/FlashOvernight2400/Keys7low/`（只写此目录；Keys3 已冻结）。分支
`research/flash-overnight-2400`，冻结基线 `4793cb5a`。不 commit。

## 阶段 1：域与冻结材料（~30 min）
* 读 `FinalNight2400/LowSeven/Summary.md`、`Night2400/VerifyFibers.py`、`Session20261126/PivotCheck.py`、
  `Nov25/Compose/Compose.py`、`GeminiFrontier/November28/{Results,SubmittedProof}.md`、
  lead 侦察 `Lead718Progress.md`。
* 域确认：44 个首值；冻结包排 30；Gemini 冻结结果排 `h=66`；余 13
  `[2,4,6,8,12,22,28,30,36,40,42,46,58]`。h=66 的排除为 Gemini weight-12 定价 + 二次互反外 Euler
  引理（冻结、独立复核），本包不复证、只引用并核对 `Results.json` 条目与 `ReviewVerify.py`。
* 精确首值数据：逐 h 重算 `X=7^18·P^h`、`S=odd σ(X)`、`D=nonsupport(S,X)`（与 lead 侦察的 base
  bit 表一致，如 h=2: 228 bit、h=58: 4937 bit）。

## 阶段 2：D(h) 分解（~25 min）
* discovery 用 FactorDB + sympy 定位因子；所有因子在包内精确复除并用确定性 MR/ECPP 复证。
* 完全分解：h=2,4,6,8；h=12 通过“闭合森林交叉提取”（`Φ_13(P) | Φ_39(P)`，D(h=38) 的 roots）
  得到三个大素数并证明素性。
* h=22,28,30,36,40,42,46,58：余 241–735 位合数余因子，FactorDB 无分解；登记为精确障碍。
* h=8 的两个大素因子（83/106 bit）不在冻结 ECPP 书内，用 `Overnight31Two/EcppGen.make_chain`
  生成新链，`NightSevenForest/Release/PrimeCheck.level` 复放到 64-bit 终点。

## 阶段 3：森林构造与生长（~60 min）
* 从 30 个冻结闭包森林 + `NightSevenForest/Release` + `UnifiedEvening2400/B/Slim` 采 27092 条候选
  供体边（`adj718.json.gz`）；按 root 匹配移植子树，`FastForest` 评价。
* 纯全池嫁接/简单移植不足（h=2 最佳 5419 bit vs 需 7973）；用“见证路径残余 σ 分解 + 供体边过滤
  `q | σ_odd(z^f)`”生长（`Grow718.py`），每条新边精确复验整除与素性。
* **h=8 生长成功：8103 bit（floor 2438 > 2400）**，冻结 `validate_forest` + `Compose.Forest.lower` +
  `PivotCheck.exact_leaf` 双界一致，证书 `certs/Closed718_h8.json`（新 51 边、全节点素证）。
* 其余首值生长中；已登记的最佳可证实下界 + 缺口见 `Proof.md` §2.3 / `Summary.json`。

## 阶段 4：验证与交付
* `Verify7low.py`：A 域 / B D(h) 分解 / C 新排除双界重放 / D 余域诚实登记；`--full` 重放冻结
  `VerifyFibers.py` 与 Gemini `ReviewVerify.py`。当前 PASS。
* 交付：`Proof.md`、`Summary.json`、`Residual718.json`、`certs/{Residual718.json,
  Closed718_h8.json, ecpp718_subset.json.gz, ecpp718_new.json}`、`Verify7low.py`、
  discovery 脚本 `FactDB718.py / FactorExtract718.py / Pool718.py / Cell718.py / FinalData718.py /
  Grow718.py / BuildSummary718.py`。
* **状态：`NON_CLOSED`**——44 域中 30(冻结)+1(Gemini)+1(本轮 h=8)=32 已排，余 12 首值开放
  `[2,4,6,12,22,28,30,36,40,42,46,58]`；不声明整键、不声明闭片。
* 生长实验（h=2/4/6/12/58）在本轮截止时的已认证森林下界分别为 5419/4756/5326/4934/5133 bit，
  缺口 2554/3217/2647/3039/2840 bit（均 `<10^2400`，故这些首值仍开放，未计入任何排除）。
* 最终复验：`Verify7low.py` exit 0；`--full` 重放冻结 `Night2400/VerifyFibers.py`（Low18）PASS。
  Gemini `ReviewVerify.py` 因冻结 pin 的 sha256 与工作树不一致而 abort（包外 hash-pin 漂移），
  其 `(7,18): Excluded=[66]` 条目本身已在 Verify7low A 段结构核验。
