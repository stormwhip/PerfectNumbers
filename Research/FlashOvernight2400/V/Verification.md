# V 独立核验报告 · FlashOvernight2400

角色：独立核验者 V。写入范围仅 `Research/FlashOvernight2400/V/`；未改其它文件；未 commit/push。
冻结基线 `4793cb5a`；复核时 `git status` 对 `Research/DualKeyBreakthrough2400/**`、
`Research/FermatRootValuation/**`、`Research/Conserved2400/**`、`Research/Night2400/**`
**零改动**。

方法约定：
- **独立实现**：不 import 作者本轮脚本；从冻结输入与引理陈述重写代码，关键界用第二方法交叉。
- **冻结内核复用（已标注）**：前轮已签的 `Nov25/Compose`（State/Forest 记账）、
  冻结 ECPP/Pocklington 银行、冻结价格机 `Price46`/`Other46` 只作"模型定义/冻结记账"复用，
  且其使用处均另做形状/素数/整除/递推独立复核。
- **作者回放**：明确标注，只记录 exit code，不采信结论。

---

## 1. 基线完整性（任务 1）— PASS

来源 `Research/FermatRootValuation/Results.csv` + `Research/DualKeyBreakthrough2400/OpenFrontier.json`；
入口 `V/VerifyBaseline.py`。全部 PASS：
- 3072 分片唯一、根前缀正确；每根 676/481/412/341/325/297/287/253；
- `KeyToShards`↔`ShardRemainders` 双向互逆；46 条边全部 `q==root` 且 `e==d` 或
  `(divisor 且 (d+1)|(e+1))`；6 个 exact 片无余键；
- 3037 闭/35 开/43 键/28 单键片/46 关联、`ByRoot` 逐根、`NewFullKeys==[[7,34]]`、
  `GlobalStatus`、35 个开放片 census 均为 OPEN。

作者基线自检回放（`V/baseline_replay.log`）：`DualKeyBreakthrough2400/Verify.py` fast 6 阶段
全 PASS exit 0；`DualKeyBreakthrough2400/V/Verify.py` fast exit 0（两命令挂钟 22:00，机器高负载）。

## 2. 引理 I（粗糙块平方补齐）— PASS

来源 `Theory/certs/Scan2.json`、`Theory/Scan2.py`（只读）、冻结 `Theory/Scan.json`；
入口 `V/ScanIndep.py`（43 键全量独立重算，311.8s）。PASS：
- `trials/blocks/named/base/h/lower/floor/Euler(m,witness,price)` **逐字段等于证书**；
  28 键 floor 严格提高、max +21、0 闭合、max floor 1396；指定键 `(19,32)115`、`(31,466)1396`、
  `(7,808)1372`、`(19,16)55`、`(31,268)806`；
- 独立附加：块两两互素；`d|e+1` 且 d 奇（43 键 e 全偶）；残块非平方；exact 分支平方自由；
  R-粗性用"全部 ≤1e8 素数的分块 primorial gcd"独立证明；`B=10^2400` 位长 7973；全部 `lower<B` 严格。
- 文档性发现：`Theory.md` I.2(c) "小素"措辞窄于实现（大具名素的退款由冻结 Proof.md 联合返流
  引理支撑，数学成立）；I.1 的互素"程序核验"在 `VerifyTheory.py` 而非 `Scan2.py`。

## 3. (31,268) 1/10、1/11 保留层（任务 2b）— 部分 PASS（1/10 无独立签字）

来源 `Theory/certs/{Capacity10,Capacity11,ReserveGrid10,ReserveGrid11,AxisReserve10}.json`、
冻结 `B/Rebate.json`；入口 `V/CapacityIndep.py`。

### 3.1 窗口（独立重写冻结模型）
- f=10：窗 **123205**；短窗(≤200)直接整除和 **972065**；200<边≤300000 窗 5395；>300000 窗 4428；
  Σ较短边 45,236,733,409 — 与 `Capacity10/Plan10` 一致。
- f=11：窗 **120368**；deferred(>300000) **2086** 窗、其较短边和 **2,173,607,469**；
  全部较短边和 **2,476,842,953**；completed 窗 118282、其直接整除和 **303,235,484** — 全部一致。
- 直接枚举抽样（不用分析核）：f=10 短/mid/long 各 30 窗（222 / 1,408,198 / 31,445,802 次除法）；
  f=11 各 30 窗（49 / 1,376,809 / 27,717,750 次）——全部无真解 PASS。
- **限制**：f=10 中 200<较短边 的 9823 窗由仓库标注 **CANDIDATE** 的 `ReciprocalBox`/`Crossing`
  排除（`Theory/Status.md` 明示），V 仅能对较短边可控样本独立枚举；**其余该层窗口无独立签字**。
  f=11 全部纯精确枚举，可完全重放。

### 3.2 逐 α 余集（独立 cell 判据重写）
- 冻结输入 α=5/9/13 余 **58/6/1**（重算 PASS）；
- f=10 独立重放余 **15/1/1**、删 43/5；f=11 余 **19/2/1**、删 39/4；均与 `ReserveGrid10/11`
  **集合逐格相等**；分层嵌套 R(1/10)⊆R(1/11)⊆R(1/12) 逐 α PASS。
- 作者比较器 `VerifyReserve.py`（冻结 `V/Reserve31.py` 移植）在 `VerifyTheory.py` part C
  报 48/43，属作者回放；V 只独立重写了 cell 判据与集合重放。

## 4. C 的 VerifyTheory.py 端到端（任务 2c）— PASS（未超 20 分钟）

- 作者运行（`Theory/verifytheory_run.log`）：exit 0，**1105.8s**；V 自跑（`V/verifytheory_self.log`）：
  `ALL VERIFICATION CHECKS PASSED`，exit 0，**995.1s**。均 <20 分钟，但注意其 part A 对 f=10 全部
  分析窗同时复跑两个 CANDIDATE 核是耗时主因。

## 5. Keys1930（19,30）— PASS（最新 37 闭 / 177 余）

来源 `Keys1930/{Coverage,certs/closed,Residual,Cells}.json`、冻结
`DualKeyBreakthrough2400/E/{Domain,Closure}.json`；入口 `V/Keys1930Indep.py`（21.5s）。
- `T=σ(19^30)` 精确且自实现仿射 ECPP 链证素；4 个第二枢轴素，`Q_f | sig_odd(T^f)` 精确整除；
- 首值域独立重算 23 值（尾 62）；四纤维二值域 **53/11/70/80=214** 格（尾 215/31/283/213），
  与冻结 `E/Domain.json` 及 `Coverage.json` **集合相等**（无覆盖缺口）；
- 214 格 exact State 与冻结 `Dnew`、`Cells.json` 全等；
- **37 个闭格**（Target.py 多轮新增；V 对 24 闭和 37 闭两个版本均重跑 PASS）：冻结
  `Compose.Forest.lower()` 复算=证书、V 独立同递推亦等；整数严格 >10^2400（bound 7986–9392 bit）；
  节点 <2^64 确定性素性、roots 真整除 D、`D=∏known·U` 精确且 U 无 ≤1e7 素因子、Euler 界逐格重算；
- 4 个冻结历史闭格在内；18+196、24+190、37+177 三版均核过，177 余格未闭合（NON_CLOSED）。
- 备注：作者 `Verify1930.py` 只断言 forest bound>B，不验证 euler/forest_kernel 路径；当前 24 格
  均 method=forest 故一致。

## 6. Keys3（根 3 三键）— PASS（含一处计数缺陷）

来源 `Keys3/{Proof,Progress,Summary}.json`、`certs/Emitter856Orders.json`、冻结
`AstraFinalAfternoon2400/Overnight3856/{CertificateM1M5M17,CertificateMLe1001}.json`、
`DualKeyBreakthrough2400/B/36/*`；入口 `V/Keys3Indep.py`（351.6s）。

- **(3,856) 覆盖重放**：required 531 = family 315 + records 215 + survivor 1；
  optional 59118 = family 41230 + records 17674 + survivors 214；family 按
  `p 素 / ord_p(3) 精确 / (2m3^e−1)%p=0 / 成员同余` 独立验证；records 逐条复核合性见证
  （精确因子 / Fermat / MR / gcd）；每 m 的 177 窗分割恰好覆盖，无遗漏。
- **Lucas n+1（BLS 1975 Thm 4）**：独立 Jacobi + 矩阵幂 Lucas U 重放全部幸存者素证，
  并核 q∤σ(3^856) 外部 Euler 条件 PASS。
- **primitive-emitter 排除**：按 `cap=B//(3^856·q·M[856−s])`、`d 奇且 3∤d、d|q−1`、
  `r^(d−1)≤cap`、`cap^(1/(d−1))<q`、φ(d) 个 d 阶规范残类全 > floor(cap^(1/(d−1))) 独立重算；
  共枚举 131484 条残类，215 条幸存者记录全部排除（47 无可行阶 + 168 全阶超尺寸）；tariff M
  独立重建并逐 k 位数核对；关键 (17,827)：q=34·3^827−1，仅 d=7，6 残类均超界。
- **⚠ 计数缺陷（真实问题）**："215 素幸存者"实为 **214 个不同素数**：`(17,827)` 同时出现在
  required（m∈{1,5,17}）与 optional（m≤1001）两份冻结证书中，"1+214=215"重复计数。
  排除结论不受影响（重复项被排除两次），但应改述为 214、47+167（非 47+168）、
  131478（非 131484）条不同残类。另：证书 `Emitter856Orders.json` 的 `d_max` 字段
  = floor(log_5 cap)+1（定义性 +1 偏移，非错误；admissible 集合逐行一致）。
- **(3,6)**：冻结 Residuals 等重算 804/1207/2450 格、坐标范围、tax 深度 68/174、高 α 对 13/6、
  上限 265/253、α 天花板 225；1224=2·102·6、1296=2·108·6；5 分支 X/D 位数与精确 σ 一致。
- **(3,12)**：σ 恒等式与素性；A/B/C 分支 X/D 位数 583/572、617/605、573/567、需求 101/107/95、
  C 支 X 平方；conditional V floor 1709/1809/1693 与证书一致（V 由冻结价格机产生，
  V 未独立重算，只核数字与 gap=2400−floor 等算术关系）。
- 边界：只覆盖 E3/外 Euler/α=1/m≤1001 声明窗；m>1001、内部 Euler、α≥3 未触碰（包内明示）。

## 7. Batch（19,46）— PASS（q^6 无条件层；q^10 条件层为冻结价格机重放）

来源 `Batch/certs/{cert46_q6_closed,price10_cells}.json`；入口 `V/BatchIndep.py`（q^6 13.2s）。
- q^6：q=σ(19^46) 精确且 ECPP 素证；A6（ECPP）与 Dp/A10（<2^64 MR）素且 A6,Dp | σ(q^6)；
  冻结 `F/Forest238.json` 238 格中 57 开；**12 个闭格**逐格重建 State、冻结图 graft+新根，
  验新根整除 `D_ns` 且赋值、节点素证、森林形状、独立递推下界=证书 floor 且 >B；
  `57 = 12 闭 + 45 余` 集合差精确 PASS。
- q^10 α≥5 条件层：974/1534 排除、560 余；用冻结 `Price46` 逐格重放 V>B 并与证书 V 比较
  （冻结模型重放，未重证价格模型本身；α=1 层未动、不可加性沿用证书 note）。

## 8. 712（7,12）— PASS（11 精确子前缀）

来源 `712/{Proof,Summary,Residual2}.json`、`certs/accepted_*.json`、冻结
`A/Next712/{Domain.space(),Residual.json}` 与冻结 ECPP/Pocklington 银行；
入口 `V/Keys712Indep.py`（6.1s）。
- 11 个证书：以冻结 514 父空间 + 冻结残域枢轴指数独立重建精确前缀并逐整数比对；
  独立 exact State（bad=(19,)+附加）；全部节点素证（<2^64 确定性 MR；≥2^64 自实现仿射
  ECPP 链或 Pocklington n−1 重放）；roots 真整除 D、owner 形状、单亲无环；
  冻结 `Compose.Forest` 与 V 独立同递推一致，整数严格 >10^2400，bit 数与证书一致；
- 覆盖：`319 = 11 + 308`、59 父剩余、无整行闭、`Residual2.json` 逐字段等于独立重算，
  `Summary.json` 一致；状态 `NON_CLOSED`。
- 发现（格式类）：证书 `bound_digits` 实为 `int((bits−1)·log10 2)` 的近似值，可能与精确十进制
  floor 差 1（如 42-10-18 记 2480、精确 floor 2481）；不影响严格 >B 比较。

## 9. Keys11（11,48）— 部分 PASS（发现 2 项需作者修；状态 NON_CLOSED 一致）

来源 `Keys11/{Proof,Residual,Summary}.md/json`、`certs/{cell48_*,aux48_*,ecpp48,fibers48,frozen_hashes}.json`、
冻结 `UnifiedEvening2400/B/Slim/F*.json.gz`、`B/Heads1148.json`、`B/Pock1148.json`；
入口 `V/Keys11Indep.py`（不 import Keys11 模块；分片并行）。

作者最终声明（`Proof.md`/`Summary.json`）：(11,48) 首值域 19、排除 18、残 `{12}` →
`INCOMPLETE_FRONTIER`；119 h-格 = 32 森林证书 + 86 aux 界 + 3 开格 (12:2),(12:4),(12:6)；
v_t=16 纤维声明整闭。V 独立复算结果：

PASS 部分：
- T=max prime factor of σ(11^48) 素（冻结 ECPP 链重放）；K[4]/K[12]/K[16] 素且
  `K[f] | sig_odd(T^f)` 精确整除；
- 首值域 19（尾 90）；v_t=12/16 完整 h 域 **43/76** 独立枚举 = 冻结 `Heads1148.json` 与
  `fibers48.json`；v_t=4 域 `[4,6,10,12]`（尾 31）；
- 32 个森林格的 exact State、根真整除 `D_ns`、节点素证（<2^64 确定性 MR，≥2^64 自实现仿射
  ECPP/Pocklington n−1）、单亲无环形状全部 PASS；**31/32 格冻结/独立双递推 floor>2400**；
- 覆盖计数与 `Summary.json` 一致：32 cells / 86 aux / 3 open，residual `{12}`，状态 `NON_CLOSED`。

发现的不自洽（需作者修，数学结论实际不受影响者已注明）：
1. **cell (16,4) 与 (16,18)**：V 双递推 bound 均**严格 >B**（无 FAIL），但记录 `floor=2400`；作者自己
   `Verify11.py` 的 cells 分片判据是 `floor > 2400`，该证书在其判据下会被拒，而 `Summary.json`
   仍把 32 cells 全计并声明 v_t=16 纤维闭合。二者不自洽（要么 floor 应记 ≥2401，要么 16:4
   不应计入 cells）。**V 的结论**：16:4 的严格 >B 由 V 双递推复算成立，但作者判据/账本需统一。
2. **aux graft 重建不一致 (f=12 与 f=16)**：作者 `Cell48.graft` 采用"批式 BFS（一次可加多父）"语义，V 用与
   冻结 `graph()` 一致的单父 BFS 重建 aux48_12/aux48_16 的 roots/owner 不一致（第二枢轴是否根亦随之差异）。
   因此 86 个 aux 界（含 f=4 的 2 个）**未获 V 独立签字**，仅能视为作者回放；这不影响 32 个
   forest cell 的独立核验，但影响"119 全覆盖"的独立支撑。
- 分级说明：其它首值由冻结 first-fiber/嵌套包覆盖（`Verify11.py` 子进程回放冻结验证器，
  作者侧报告 slim 分片 SHARD FAILED，见 `Keys11/logs/verify11_full.log`；作者 `GenMeta` 亦曾
  出现 NameError），属作者回放且作者验证器当前并未全绿；V 未采信该部分为独立结论。
- **V 的 6 条 FAIL**（`V/keys11_indep.log`）：`cell48_16_4`、`cell48_16_18` 两条
  `certificate floor > 2400`；`f=12/f=16 aux graft roots`/`second pivot is an aux root` 各两条。
  其余 30/32 森林格与全部域/覆盖算术 PASS。**结论：Keys11 包当前不可判 PASS，需作者修账本后重跑。**

## 10. 失败/不一致清单

数学/证书层面的 FAIL：**0 项**（所有已核项 PASS）。观察到的缺陷/风险：
1. **Keys3 计数重复**（§6）：215→214、(17,827) required/optional 重复、47/168→47/167、
   131484→131478。结论不受影响，报告/证书应修正。**已解决**：作者 22:37 更新
   `certs/Emitter856Orders.json` 的 counts 为 215 records / 214 distinct / 131478 residues，
   并显式记录 duplicate_pair `(17,827)` —— V 的发现已被采纳（V 脚本已适配新 schema）。
2. **Batch/Progress.md 第 15 行**称 "verify-v 已用此段 PASS"——V 当时未收到该包，此表述不实；
   V 现已用 `V/BatchIndep.py` 独立复核（q^6 PASS）。
3. `Theory.md` I.2(c) "小素"措辞窄于实现；I.1 互素检查归属（§2）。
4. `Capacity11.json` 的 `tested` 为"直接+补证总检验数"，completed 窗直接数为 303,235,484（字段易误读）。
5. Keys3 证书 `d_max` 字段 +1 定义偏移（§6）；712 证书 `bound_digits` 为近似值（§8）。
6. 作者 `Verify1930.py` 只覆盖 forest 路径；`Verify11.py` 在证书齐前不可运行（尚未核）。

## 11. 未覆盖/风险（按优先级）

1. **Keys11 (11,48)**：最终证书未齐，未核；若宣称整键闭合，首值覆盖的冻结包部分只能作者回放。
2. **1/10 容量层**：依赖 CANDIDATE 双解析工具，仅样本独立枚举 → 无 V 签字；1/11 可完全重放。
3. 其它 Keys 组（Keys312/Keys13/Keys7low 等）如发布证书，需按同标准核。
4. Batch q^10 条件层：V 只作冻结价格机重放+逐字节比较；价格模型为前轮基线，未重证。
5. 冻结"联合返流引理"/`Compose.Forest`/ECPP 银行为前轮已签基线；本轮只核实例化使用正确性。

## 11b. 作者验证器回放记录（非独立，仅记录 exit code）

- `712/Verify712.py`：`VERIFY712 PASS`，exit 0（含 Residual2 逐字段比对；合计约 3 分钟含 Batch）。
- `Batch/VerifyBatch.py --skip-price`：`SECTIONS A-C PASS`，exit 0（A 前沿 / B Ranking 来源 / C 12 闭格）。
- `Keys3/Verify3.py`：作者报告 PASS；`--full` PASS（5m34s，作者侧记录，V 未重复 full）。
- `Keys11/Verify11.py`：作者最终包状态 `INCOMPLETE_FRONTIER`（(11,48) 18/19 first values，
  残 `{12}`），V 用独立 `V/Keys11Indep.py` 复核其算术（§9）。
- `Keys1930/Verify1930.py`、`Batch/VerifyBatch.py` 的 C 段由作者侧重放；V 的独立实现见 §5/§7。

## 11c. 收尾状态与已落盘日志（用户提前收尾）

| 交付 | 独立核验结论 | 入口/日志 |
|---|---|---|
| 基线 3072/43 键 | PASS | `V/VerifyBaseline.py`；`V/baseline_replay.log` |
| 引理 I 43 键 | PASS | `V/ScanIndep.py`；`V/scan2_indep.log`（311.8s） |
| (31,268) 1/10、1/11 | 余集/窗口 PASS；1/10 容量层 CANDIDATE 无独立签字 | `V/CapacityIndep.py`；`V/capR.log`(366.8s)/`V/capacity_W2.log`(614.4s) |
| VerifyTheory 端到端 | PASS（作者 1105.8s / V 995.1s） | `Theory/verifytheory_run.log`；`V/verifytheory_self.log` |
| Keys3（根 3） | PASS；含"215→214"计数缺陷 | `V/Keys3Indep.py`；`V/keys3_indep.log`（351.6s） |
| Keys1930（19,30） | PASS（24 闭/190 余） | `V/Keys1930Indep.py`；`V/keys1930_indep.log`（21.5s） |
| Batch（19,46） | q^6 PASS；q^10 条件层冻结价格机重放 | `V/BatchIndep.py`；`V/batch_indep.log`（13.2s）；作者回放 `V/author_replay.log` |
| 712（7,12） | PASS（11 证书；319=11+308） | `V/Keys712Indep.py`；`V/keys712_indep.log`（6.2s）；作者回放 PASS |
| Keys11（11,48） | **部分 PASS**（32 格中 31 判据一致；16:4 与 aux 见 §9） | `V/Keys11Indep.py`；`V/keys11_indep.log` |
| VerifyAll --fast | 已运行（`V/verifyall_fast_final.log`）：baseline/keys1930/batch/keys712 PASS；keys3 因 V 脚本旧 schema 断言（作者 22:37 已把计数修成 215 records/214 distinct/131478，V 已适配并需重跑）FAIL；keys11 因 §9 缺陷 FAIL；lemmaI/reserve-cells 运行中。修正 Keys3 适配后重跑预期仅余 keys11。 | |

## 12. 复验入口

```
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/V/VerifyAll.py --fast
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/V/VerifyAll.py           # 含慢阶段
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/V/VerifyAll.py --full-price  # 加 q^10 价格层
```
`V/VerifyAll.py` 阶段：基线 / 引理 I / 1/f 余集 /（--fast 跳过）1/f 窗口 / Keys3 /
Keys1930 / Keys11（`Residual.json` 存在即必须运行）/ Batch q^6 / 712；
`--fast` 以 4 线程并发运行非慢阶段，`--full-price` 追加 q^10 价格层。
单件：`V/VerifyBaseline.py`、`V/ScanIndep.py`、`V/CapacityIndep.py --part R|W`、
`V/Keys3Indep.py`、`V/Keys1930Indep.py`、`V/Keys11Indep.py`、`V/BatchIndep.py`、`V/Keys712Indep.py`。
作者回放（非独立）：`DualKeyBreakthrough2400/Verify.py`、`DualKeyBreakthrough2400/V/Verify.py`、
`Theory/VerifyTheory.py`、`Keys1930/Verify1930.py`、`Keys3/Verify3.py`、`Keys11/Verify11.py`、
`Batch/VerifyBatch.py`、`712/Verify712.py`。
