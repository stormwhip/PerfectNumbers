# V 独立核验报告 · FlashOvernight2400（滚动更新）

角色：独立核验者 V。写入范围仅 `Research/FlashOvernight2400/V/`；未改其它文件；未 commit/push。
冻结基线 `4793cb5a`；`git status` 复核 `Research/DualKeyBreakthrough2400/**`、
`Research/FermatRootValuation/**`、`Research/Conserved2400/**`、`Research/Night2400/**` **零改动**。

方法：独立实现优先（不 import 作者本轮脚本；冻结前轮内核仅作"模型定义/记账"复用并逐项复核）；
无法独立的一律标注"作者回放"。每条结论给来源文件、复算方法、结果。

---

## 1. 基线完整性（任务 1）— PASS

来源：`Research/FermatRootValuation/Results.csv` + `Research/DualKeyBreakthrough2400/OpenFrontier.json`。
入口 `V/VerifyBaseline.py`。

- census 3072 分片唯一、根前缀编码正确；每根 676/481/412/341/325/297/287/253。
- `KeyToShards` ↔ `ShardRemainders` 双向互逆 PASS；46 条边全部满足 `q==root` 且
  `e==d` 或 `(mode=='divisor' and (d+1)|(e+1))`；6 个 exact 片无余键。
- 计数 3037 闭 / 35 开 / 43 键 / 28 单键片 / 46 关联、`ByRoot` 逐根、`NewFullKeys==[[7,34]]`、
  `GlobalStatus=INCOMPLETE_FRONTIER`、35 个开放片 census 结果均 OPEN：全部 PASS。
- 作者基线自检回放（`V/baseline_replay.log`）：`DualKeyBreakthrough2400/Verify.py` fast 6 阶段全 PASS
  exit 0；`DualKeyBreakthrough2400/V/Verify.py` fast exit 0（两命令合计挂钟 22:00，机器高负载，仅供记录）。

## 2. 引理 I（粗糙块平方补齐）— PASS

来源 `Theory/certs/Scan2.json`、`Theory/Scan2.py`（只读）、冻结 `Theory/Scan.json`。
入口 `V/ScanIndep.py`（43 键全量独立重算，311.8s）。

- 43 键的 `trials / blocks(d,x,c,exact,a3) / named / base / h / lower / floor / Euler(m,witness,price)`
  **逐字段等于证书**；28 键 floor 严格提高、最大 +21、0 闭合、max floor 1396。
- 独立附加检查：块两两互素；`d|e+1` 且 d 奇（43 键 e 全偶 ⇒ e+1 奇）；残块非平方；
  exact 分支 `x<R^3` ⇒ 平方自由；R-粗性另用"全部 ≤1e8 素数的分块 primorial gcd"独立证明
  （不依赖作者的算术级数假设）。`B=10^2400`，`bit_length=7973`；全部 `lower<B` 严格。
- 指定键 floor：`(19,32)115`、`(31,466)1396`、`(7,808)1372`、`(19,16)55`、`(31,268)806`。
- 文档性发现：`Theory.md` I.2(c) 说"具名退款仅小素"，实现把 R-级数试除发现的 >1e5 大奇重素也
  纳入具名退款（数学上由冻结《联合返流引理》对任意位置成立支撑，非错误，仅文字窄于实现）；
  I.1"程序核验互素"实际在 `VerifyTheory.py` 而非 `Scan2.py`。

## 3. (31,268) 1/10、1/11 保留层（任务 2b）— 部分 PASS（1/10 无独立签字）

来源 `Theory/certs/{Capacity10,Capacity11,ReserveGrid10,ReserveGrid11,AxisReserve10}.json`、
冻结 `B/Rebate.json`。入口 `V/CapacityIndep.py`（--part W / --part R）。

### 3.1 窗口（独立重写冻结模型，未 import 作者 Capacity 脚本）
- f=10：窗口 **123205**；短窗(较短边≤200)直接整除和 **972065**；200<边≤300000 窗 5395 个；
  >300000 的 4428 个；Σ较短边 45,236,733,409 — 与 `Capacity10` 计划计数一致。
- f=11：窗口 **120368**；deferred(>300000) 窗 **2086**、其较短边和 **2,173,607,469**；
  全部较短边和 **2,476,842,953**；completed 窗 118282、其直接整除和 **303,235,484** — 全部与证书一致。
- 抽样直接枚举（不使用分析核）：f=10 短/mid/long 各 30 窗（222 / 1,408,198 / 31,445,802 次除法）；
  f=11 短/mid/long 各 30 窗（49 / 1,376,809 / 27,717,750 次）——全部无真解 PASS。
- **限制**：f=10 中 200<较短边 的 9823 窗由冻结 CANDIDATE 工具 `ReciprocalBox.box`/`Crossing.cross`
  排除（仓库 `Theory/Status.md` 明确标注 CANDIDATE）；V 只能对其较短边可控的样本独立枚举，
  **其余窗口无独立签字**。f=11 全部为纯精确枚举（无 CANDIDATE 工具），可完全重放。

### 3.2 逐 α 余集（独立 cell 判据重写；未 import 作者 CapResolve/ReserveRun）
- 冻结输入 `Rebate.json`：α=5/9/13 余 **58/6/1**（重算 PASS）。
- f=10 独立重放：余 **15/1/1**、删 43/5；f=11：余 **19/2/1**、删 39/4 ——
  与 `ReserveGrid10/11.json` **集合逐格相等** PASS；分层嵌套 R(1/10)⊆R(1/11)⊆R(1/12) 逐 α PASS。
- 作者侧比较器（`VerifyReserve.py`，冻结 `V/Reserve31.py` 的移植）在 `VerifyTheory.py` part C
  报告 48/48 与 43/43，属作者回放，记录不采信。

## 4. C 的 VerifyTheory.py 端到端（任务 2c）— PASS（<20 分钟）

- 作者侧运行（`Theory/verifytheory_run.log`）：exit 0，**1105.8s ≈ 18.4 分钟**。
- V 自跑同命令（`V/verifytheory_self.log`）：`ALL VERIFICATION CHECKS PASSED`，exit 0，
  **995.1s ≈ 16.6 分钟**。均未超 20 分钟阈值（非"过慢"），但注意到其 part A 对 f=10 全部分析窗
  同时复跑两个 CANDIDATE 核，是耗时主因，不影响"1/10 层无独立签字"的结论。

## 5. Keys1930（19,30）— PASS（最新 24 闭 / 190 余）

来源 `Keys1930/{Coverage,certs/closed,Residual,Cells}.json`；冻结 `DualKeyBreakthrough2400/E/{Domain,Closure}.json`。
入口 `V/Keys1930Indep.py`（不 import 任何 Keys1930 模块）。

- `T=σ(19^30)=243270318891483838103593381595151809701` 精确且经**自实现仿射 ECPP 链**证明素数；
  4 个第二枢轴素（Q2 8 步 ECPP），且 `Q_f | sig_odd(T^f)` 精确整除。
- 首值域独立重算 23 值（尾 62）；四纤维二值域独立重算 53/11/70/80=**214** 格（尾 215/31/283/213），
  与冻结 `E/Domain.json` 及 `Coverage.json` **集合相等**（无覆盖缺口）。
- 214 格逐格 exact State（D/base/rows/fixed_euler）与冻结 `Dnew`、`Cells.json` 全等。
- **24 个闭格**（自 21:50 版 18 格扩展到含 Target.py 新增 1_90/1_94/12_138/18_74/18_90/18_92）：
  冻结 `Compose.Forest.lower()` 复算 = 证书；V 另写同递推独立重算亦相等；整数严格 >10^2400
  （bound 7986–9392 bit > 7973 bit）；全部森林节点 <2^64 确定性素性 PASS；roots 真整除 D；
  `D=∏known·U` 精确且 U 无 ≤1e7 素因子；Euler 分支界逐格重算等于证书。4 个冻结历史闭格在内。
- **状态**：190 余格；作者 `Target.py` 仍在推进，若证书再更新需重跑（脚本数据驱动，重跑即最新）。
- 备注：作者 `Verify1930.py` 只断言 forest bound>B，不验证 euler/forest_kernel 路径；当前
  24 格均 method=forest 故一致；若以后用 euler/kernel 闭格需扩展其验证器。

## 6. Keys3（根 3 三键）— PASS（含一处计数缺陷）

来源 `Keys3/{Proof,Progress,Summary}.json`、`certs/Emitter856Orders.json`、冻结
`AstraFinalAfternoon2400/Overnight3856/{CertificateM1M5M17,CertificateMLe1001}.json`、
`DualKeyBreakthrough2400/B/36/*`。入口 `V/Keys3Indep.py`（不 import Keys3 模块）。

- **(3,856) 覆盖重放**：required 531 = family 315 + records 215 + survivors 1；
  optional 59118 = family 41230 + records 17674 + survivors 214 ——
  family 全按"`p` 素、ord_p(3) 精确、`(2m3^e−1)%p=0`、成员同余"独立验证；records 逐条复核
  合性见证（精确因子/Fermat/MR/gcd）；每 m 的 177 窗分割恰好覆盖，无遗漏。
- **Lucas n+1（BLS 1975 Thm 4）**：V 用独立 Jacobi + 矩阵幂 Lucas U 重放全部幸存者素证
  （q+1 因子分解、Jacobi(D|q)=−1、各素因子 U 条件、外部 Euler 条件 q∤σ(3^856)）PASS。
- **primitive-emitter 排除**：对每个幸存者按
  `cap=B//(3^856·q·M[856−s])`、`d 奇且 3∤d、d|q−1、d≤floor(log_5 cap)`、`r^(d−1)≤cap`、
  `cap^(1/(d−1))<q`、φ(d) 个 d 阶规范残类全 > floor(cap^(1/(d−1))) 独立重算；
  共枚举 131484 个残类，215 条幸存者记录全部排除（47 条无可行阶 + 168 条全阶超尺寸）；
  关键 (17,827)：q=34·3^827−1，仅 d=7，6 个残类均超界。tariff M 独立重建并逐 k 位数核对。
- **⚠ 发现的计数缺陷**：所谓"215 素幸存者"实为 **214 个不同素数**：
  `(17,827)` 同时出现在 required（m∈{1,5,17}）与 optional（m≤1001）两份冻结证书中，
  "1 required + 214 optional = 215"是重复计数。排除结论不受影响（重复项被排除两次），
  但应改述为 214 个、47+167（而非 47+168）、131478（而非 131484）个不同残类。
- 另注：证书 `Emitter856Orders.json` 的 `d_max` 字段 = floor(log_5 cap)+1（比扫描上界多 1，
  定义性偏移，非错误）；`admissible` 集合经逐行比较完全一致。
- **(3,6)**：冻结 `Residuals.json` 等重算 804（B2-150）/1207（B256）/2450（B156）格、坐标范围、
  tax 深度 68/174、高 α 对 13/6、上限 265/253、α 天花板 225；1224=2·102·6、1296=2·108·6；
  5 分支 `X/D` 位数与精确 σ 重算一致（581/572、614/605、850/841、768/758、781/778）。
- **(3,12)**：σ(3^12)=797161、σ(797161)=2·398581 素数；A/B/C 分支 X/D 位数 583/572、617/605、
  573/567、需求 101/107/95、C 支 X 平方；conditional V floor 1709/1809/1693 与
  证书/`Residual312.json` 一致（V 本身由冻结价格机产生，V 未独立重算，只核了数字与
  gap=2400−floor 等算术关系）。
- **边界**：(3,856) 结论只覆盖 E3/外 Euler/α=1/m≤1001 声明窗；m>1001、内部 Euler、α≥3
  不在声明范围（包内已明示，V 未覆盖，**不得**当作整键结论）。

## 7. Batch（19,46）— q^6 PASS；q^10 条件层回放中

入口 `V/BatchIndep.py`（不 import Batch 模块；冻结 `Other46` 所有者图与 `Price46`
仅作冻结模型定义/记账）。
- q^6：q=σ(19^46) 精确且 ECPP 素证；A6（ECPP）与 Dp/A10（<2^64 MR）素数且 A6,Dp | σ(q^6)；
  冻结 `F/Forest238.json` 238 格中 57 开；12 个闭格逐格重建 State、冻结图 graft + 新根，
  验新根整除 `D_ns` 且赋值正确、全部节点素证、森林形状、独立递推下界 = 证书 floor 且 >B；
  `57 = 12 闭 + 45 余` 集合差精确 PASS。
- q^10 α≥5 条件层：974/1534 排除、560 余；V 用冻结 `Price46` 逐格重放 V>B 并与证书 V 逐字节
  比较（详见 `V/batch_indep.log`；若超时/未跑完会在下文注明）。该层条件性（α≥5、α=1 未动）
  与不可加性沿用证书 note。

## 8. Keys11（11,48）— 待核（作者证书再生中）

截至 22:30 作者正在重生成 `Keys11/certs/cell48_*.json`（35 文件时 floor 字段仍为 null，
`Verify11.py` 22:26 新版含 35 格 + aux 分支 + 继承包并行复核）。V 的设备 `V/Keys11Indep.py`
已完成：T=σ(11^48) 因子枢轴素证（ECPP）、K[12]/K[16] 整除、首值域 19/尾 90、
f=12/16 二值域 vs 冻结 `B/Heads1148.json`（15+20=35）、每格 State→森林双递推→floor>B。
证书稳定后运行并回填本节结论。

## 9. 712（7,12）— 待核（证书生成中）

`712/certs/` 仍在增长（grow_* / accepted_*），无 Summary/Report/最终 manifest。待作者发布
最终证书与验证入口后按同一标准核：素证、整除、森林下界、尺寸/丰度、覆盖分割无遗漏。

## 10. 失败/不一致清单

数学/证书层面 FAIL：**目前 0 项**（已核项全 PASS）。观察到的缺陷/风险：
1. **Keys3 计数重复**（§6）：215→214、(17,827) required/optional 重复、47/168 与
   131484 应改为 47/167 与 131478。结论不受影响，报告/证书文字应修正。
2. **Batch/Progress.md 第 15 行**称 "verify-v 已用此段 PASS"——V 在 22:30 之前并未收到/运行
   该包，此说法不实（作者预期性表述）；V 现以 `V/BatchIndep.py` 独立复核。
3. `Theory.md` I.2(c) "小素"措辞窄于实现（§2）；I.1 互素检查归属（§2）。
4. `Capacity11.json` 的 `tested` 为"直接+补证总检验数"，completed 窗直接数为 303,235,484；
   字段名易误读（§3.1）。
5. Keys3 证书 `d_max` 字段 +1 定义偏移（§6）。
6. 作者 `Verify1930.py` 只覆盖 forest 路径（§5）；`Verify11.py` 在证书未稳定前不可用（§8）。

## 11. 未覆盖/风险（按优先级）

1. **1/10 容量层**依赖仓库标注 CANDIDATE 的两个解析工具，仅样本独立枚举 → 无 V 签字；
   1/11 层可完全重放。不得把 1/10 写成"独立核实"。
2. Keys11（11,48）最终证书、712（7,12）最终证书、其它 Keys 组（Keys312/3/13/7low 等）待发布后核。
3. Batch q^10 条件层的 V 只作冻结价格机重放 + 证书逐字节比较；价格模型本身为前轮基线，未重证。
4. 冻结"联合返流引理"/`Compose.Forest` 记账为本轮之前已签基线，本轮只核实例化使用正确性。
5. Keys1930/Keys3/Keys11 若作者继续更新证书（Target/继续 growth），需以最新版重跑（脚本数据驱动）。

## 12. 复验入口

```
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/V/VerifyAll.py --fast
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/V/VerifyAll.py   # 含慢阶段
```
`V/VerifyAll.py` 依次：基线 → 引理 I → 1/f 余集 →（--fast 跳过）1/f 窗口 →
Keys3 → Keys1930 → Keys11 → Batch(q^6) →（--full-price）Batch(q^10)。
单件：`V/VerifyBaseline.py`、`V/ScanIndep.py`、`V/CapacityIndep.py --part R|W`、
`V/Keys3Indep.py`、`V/Keys1930Indep.py`、`V/Keys11Indep.py`、`V/BatchIndep.py [--skip-price]`。
作者回放（非独立）：`DualKeyBreakthrough2400/Verify.py`、`DualKeyBreakthrough2400/V/Verify.py`、
`Theory/VerifyTheory.py`、`Keys1930/Verify1930.py`、`Keys3/Verify3.py`、`Keys11/Verify11.py`、
`Batch/VerifyBatch.py`。
