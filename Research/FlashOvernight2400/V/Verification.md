# V 独立核验报告 · FlashOvernight2400

角色：独立核验者 V。范围：本轮（A/B/C/D 与 Keys 组）已落盘成果的独立复算。
写入范围：仅本目录 `Research/FlashOvernight2400/V/`；未修改任何其它文件；未 commit/push。
冻结基线：`research/flash-overnight-2400`（HEAD 8cd51abb 快照 + 冻结历史）；工作树中
`Research/DualKeyBreakthrough2400/**` 与 `Research/FermatRootValuation/**` 经 `git status` 确认零改动。

方法约定：
- **独立实现**：不 import 作者脚本；从冻结输入与引理陈述重写代码；关键界用第二种方法交叉（如
  R-粗性用"全素数 primorial gcd"独立于作者算术级数试除）。
- **作者回放**：明确标注；仅用其验证器而非采信其结论。
- **冻结内核复用**：`Compose.Forest` 记账（前轮已签基线）经 lead 授权用于森林下界；本报告标注为
  "冻结内核 + V 独立复核（形状/素数/整除/递推双实现）"。

---

## 1. 基线完整性（任务 1）— PASS

来源：`Research/FermatRootValuation/Results.csv`（3072 行 census）+
`Research/DualKeyBreakthrough2400/OpenFrontier.json`（冻结账本）。入口 `V/VerifyBaseline.py`。

| 检查 | 复算方法 | 结果 |
|---|---|---|
| census 3072 分片唯一、根前缀编码正确 | 独立解析 CSV/重建集合 | PASS（3072，根 3/5/7/11/13/17/19/31 计 676/481/412/341/325/297/287/253） |
| `KeyToShards` ↔ `ShardRemainders` 双向互逆 | 由两侧各重建一次再逐项比较 | PASS |
| 每条片-键边与 census 相容 | 逐边检查 `q==root(shard)` 且 `e==d` 或 `mode=='divisor' and (d+1)|(e+1)` | PASS（46/46） |
| exact-mode 片无余键 | 逐片检查 | PASS（6 个 exact 片全为 BASE_FORBIDDEN） |
| 计数 3037/35/43/28/46 | 独立重算 closed=3072-#open 等 | PASS |
| `ByRoot` 逐根一致 | 独立重算 Closed/Open/Keys | PASS |
| `NewFullKeys==[[7,34]]`、`GlobalStatus`、35 个开放片 census 结果均为 OPEN | 独立比较 | PASS |

作者基线自检回放（记录于 `V/baseline_replay.log`）：
- `python Research/DualKeyBreakthrough2400/Verify.py`（fast）：6 个阶段全 PASS，exit 0。
- `python Research/DualKeyBreakthrough2400/V/Verify.py`（fast 部分，24 个子检查）：exit 0；
  与前者合计挂钟 22:00（机器同时有 40+ 个其它 worker，属高负载，仅供记录）。
  未运行其 `--full`（lead 进程已在跑；本快照不作 full 签字依据）。

## 2. 引理 I（粗糙块平方补齐）— PASS

来源：`Theory/certs/Scan2.json`、`Theory/Scan2.py`（仅阅读）、冻结
`DualKeyBreakthrough2400/Theory/Scan.json`。入口 `V/ScanIndep.py`（43 键全量独立重算）。

复算内容（全部 PASS）：
- 43 键的 `trials`（算术级数试除数）、`blocks`（d,x,c,exact,a3）、`named`、`base`、`h`、
  `lower`、`floor`、Euler 分支（m/witness/price）**逐字段与证书相等**；
- 粗块两两互素、`d | e+1`、d 奇（全部 e 偶 ⇒ e+1 奇，故 `q≡1 mod 2d` 的级数条件成立）、
  残块非平方、exact 分支 `x<R^3` ⇒ 平方自由、`R=1e8` 粗性另用"全部 ≤1e8 素数的分块
  primorial gcd"独立证明（不依赖作者的级数假设）；
- `B=10^2400`，`bit_length=7973`；全部 `lower < B` 严格，`closed` 全 False，floor 最大 1396；
  28 键相对冻结 `Scan.json` floor 严格提高，最大 +21，0 闭合 — 与证书一致。

指定 5 键（floor/冻结/增益）：`(19,32) 115/94/+21`、`(31,466) 1396/1393/+3`、
`(7,808) 1372/1369/+3`、`(19,16) 55/44/+11`、`(31,268) 806/803/+3`。

发现（不影响正确性，记录用）：
1. `Theory.md` I.2(c) 写"具名退款仅对小素数"，实现（与 Scan2 相同）把 R-级数试除发现的
   >1e5 大奇重素也纳入具名退款。该扩展由冻结《联合返流引理》（`Theory/Proof.md`："m|H"）
   对任意 Euler 位置成立，故**数学上成立**；文字陈述比实现窄，建议改述。
2. `Theory.md` I.1 称"粗块两两互素，程序核验"；`Scan2.py` 本身未 assert 互素，
   互素检查在 `VerifyTheory.py` 中。我的独立脚本已重验互素（PASS）。文档归属的措辞问题。
3. 引理依赖冻结"联合返流引理"（block 的 m|H、sf(A)|H），本轮未重证该冻结引理；只重算其
   在 43 键上的实例化。属"冻结前提"，已在取证范围说明。

## 3. (31,268) 1/10 与 1/11 保留层（任务 2b）— 部分 PASS（1/10 未获独立签字）

来源：`Theory/certs/Capacity10.json`、`Capacity11.json`、`ReserveGrid10.json`、
`ReserveGrid11.json`、`AxisReserve10.json`；冻结 `B/Rebate.json`、`Theory/Capacity{12,16}.json`、
`V/Reserve31.py`。入口 `V/CapacityIndep.py`。

### 3.1 窗口计数（独立按冻结模型重写，未 import 作者 Capacity 相关脚本）
- f=10：窗口 **123205** = 证书；短窗（较短边≤200）直接整除和 **972065** = 证书；
  200<较短边≤300000 的窗 5395 个，>300000 的 4428 个；Σ较短边 = 45,236,733,409。
- f=11：窗口 **120368** = 证书；>300000 的 deferred 窗 **2086** 个、其较短边和
  **2,173,607,469** = 证书 `resolved_divisions`；全部窗较短边和 **2,476,842,953** =
  证书 `tested`；completed 窗 118282、其直接整除和 **303,235,484**。
- 抽样独立整除重放（不使用分析核）：
  - f=10：短窗 30 个、200<边≤1e6 窗 30 个、1e6 以上窗 30 个（共 90 窗，33.0M 次整数除法），
    全部无真解 PASS；短窗/F=11 抽样数见 `V/capacity_W.log`（截至本报告 f=11 抽样仍在跑）。
- **限制**：f=10 中 200<较短边的 9823 个窗在作者证书里由冻结 CANDIDATE 工具
  `ReciprocalBox.box` 与 `Crossing.cross` 排除（4,976,234 仿射盒 / 14,870,989 线性形式）。
  我仅能对其中较短边可控的样本做直接枚举；**该层其余窗口未获独立签字**。f=11 全部为
  纯精确枚举（无 CANDIDATE 工具），可完全重放。

### 3.2 逐 α 余集（独立 cell 判据重写；未 import 作者 CapResolve/ReserveRun）
- 输入冻结 `Rebate.json` 余集 α=5/9/13 为 **58/6/1**（重算 PASS）。
- f=10：独立重放得余 **15/1/1**、删 **43/5/0**；与 `ReserveGrid10.json` 集合逐格相等 PASS。
- f=11：独立重放得余 **19/2/1**、删 **39/4/0**；与 `ReserveGrid11.json` 集合逐格相等 PASS。
- 分层嵌套独立验证：R(1/10) ⊆ R(1/11) ⊆ R(1/12)（α=5/9/13 逐 α 集合包含，PASS）；
  与冻结 1/12 层（25/2/1）一致。
- 方法说明：cell 的容量界 ci/ce 由冻结精确预算恒等式重算，必要 Euler 条件（gcd、小素整除、
  Fermat、mod 7/11/19 圆分和、q|C）与 n-扫描（奇数 n；n≡m^{-1} mod 103 类）由我重写；
  冻结内核只提供 X,D,A,C,B,p,s 常量与 ECPP/森林记账。作者侧比较器
  （`VerifyReserve.py`，冻结 `V/Reserve31.py` 的移植）在其 `VerifyTheory.py` part C 中
  报告 48/48 与 43/43，属作者回放，已记录。

### 3.3 单轴 1/10
`AxisReserve10.json`：五次筛 i≤11、j≤5；九次新增排除 i=12,13,14、j=5,6。
作者 `AxisCheck.py 10` 回放（`VerifyTheory.py` part C）exit 0，五倍子阈值头 286。
**本项为作者回放**，未做独立整数重算；仅记录。

## 4. C 的 VerifyTheory.py 端到端（任务 2c）— PASS（耗时 1105.8s）

`python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Theory/VerifyTheory.py`
（作者侧运行，日志 `Theory/verifytheory_run.log`）：exit 0，全部 "ALL VERIFICATION CHECKS
PASSED"，挂钟 **1105.8s ≈ 18.4 分钟**（<20 分钟阈值；机器高负载）。内容：f=10/f=11 窗口重建 +
双分析核复跑 + 43 键独立重算 + VerifyReserve(10/11) + AxisCheck(10)。
注意：其 part A 对 f=10 同时复跑两个 CANDIDATE 核对全部分析窗，故耗时集中在 CANDIDATE 核；
这不改变"1/10 层无独立签字"的结论。我方同命令独立再跑一次用于计时（见 `V/verifytheory_self.log`）。

## 5. Keys1930（19,30）— PASS（对 21:50 版证书）

来源：`Keys1930/Coverage.json`、`certs/closed.json`、`Residual.json`、`Cells.json`、
`Growth.json`；冻结 `Research/DualKeyBreakthrough2400/E/{Domain.json,Closure.json}`。
入口 `V/Keys1930Indep.py`（未 import 任何 Keys1930 模块；State/域/素性/ECPP/森林形状自实现）。

- 枢轴：`T=σ(19^30)=243270318891483838103593381595151809701` 精确；T 经**自实现仿射 ECPP
  链重放**证明为素数；4 个第二枢轴 Q_f 证明素（Q2 含 8 步 ECPP），且 `Q_f | sig_odd(T^f)`
  精确整除 — 根真实整除 PASS。
- 域与覆盖：首值域独立重算 = 23 个值（尾从 62 起），open_first=[1,2,12,18]；
  四纤维二值域独立重算为 **53/11/70/80 = 214** 个精确 h（尾 215/31/283/213），
  与冻结 `E/Domain.json` 及 Keys1930 `Coverage.json` **集合完全相等**（无覆盖缺口/无多算）。
- 214 格逐格重算 exact State（X,D,base,fixed_euler,rows）与冻结 `Dnew`、`Cells.json` 全等。
- 18 个闭格：全部 method=forest；冻结 `Compose.Forest.lower()` 复算 = 证书 bound；
  我另写的同递推独立重算亦相等；整数严格 `>10^2400`（bound 7986–9362 bit，B=7973 bit）；
  全部森林节点 `<2^64` 确定性素性 PASS；roots 真整除 D；`D=∏known·U` 精确，
  U 经分块 primorial gcd 证明无 ≤1e7 素因子；Euler 分支界逐格重算等于证书。
- 4 个冻结历史闭格（1_106,12_140,18_104,18_105）在 18 闭格内；18+196=214 为完整划分。
- **状态提醒**：作者 `Target.py/Target.json`（22:04）正在尝试新增闭格；本签字只覆盖
  `certs/closed.json` 的 21:50 版本。最终版落盘后需重跑 `V/Keys1930Indep.py`。
- 另注：作者的 `Verify1930.py` 只断言"闭格 forest bound>B"，不验证 euler/forest_kernel
  路径；当前 18 格均为 forest 路径故一致，若作者以后用 euler/kernel 闭格，其验证器需扩展。

## 6. Keys11（11,48）— 待核（证书生成中）

截至本报告作者仍在写 `Keys11/certs/cell48_*.json`（首批 12_12、12_14、12_18、16_10、
16_12、16_14、16_22，floor 2402–2464）。`Verify11.py` 当前 `__main__` 仅覆盖域与冻结首层叶
树冒烟（SMOKE PASS 部分待跑），尚未包含新 cell 证书的 forest 复核。V 将在证书稳定后：
自建 State((11,48),(T,f),(K[f],h))、独立二值域覆盖（f=12/16 全部 h）、素数/ECPP/整除、
冻结 Forest + 独立递推双界、floor>2400 严格比较。

## 7. A（7,12）/ B（19,46）— 待核

A 的 `712/certs/` 与 B 的 `Batch/` 首批证书正在生成（22:05 仍在写）。待作者验证器与最终
manifest 落盘后，按同一标准核验：素证、整除、森林下界、尺寸/丰度不等式、覆盖分割无遗漏、
probable prime 风险。

## 8. 失败/不一致清单

数学/证书层面的 FAIL：**目前 0 项**（所有已核项 PASS）。
观察到的不一致均为文档/风险类：
1. `Theory.md` I.2(c) "小素"措辞窄于实现（见 §2 发现 1）。
2. `Theory.md` I.1 互素"程序核验"在 `VerifyTheory.py` 而非 `Scan2.py`（见 §2 发现 2）。
3. `Capacity11.json` 字段语义：`tested=2,476,842,953` 为"直接+补证总检验数"，
   completed 窗直接数应为 303,235,484；`Theory.md` 的"总计"与之一致，但字段名易误读。
4. `Theory/Progress.md` 称 "VerifyReserve.py 10/11 逐格确认（48/48、43/43）" 是作者侧
   比较器回放；V 的独立重放给出同样的余集/删除集（PASS），但 k=48/43 的逐格比较器
   路径本身未独立重写（只重写了 cell 判据）。
5. 1/10 容量层依赖 CANDIDATE 工具（见 §3.1 限制）。

## 9. 未覆盖项/风险（按优先级）

1. **1/10 容量层**：9823 个分析窗中仅样本独立枚举；其余依赖 CANDIDATE 双工具，
   无独立签字 → 不得写成"独立核实"。1/11 层可完全重放。
2. Keys1930 最终证书（Target 扩展后）需重跑。
3. Keys11 (11,48) 新闭格、A (7,12)、B (19,46) 证书待落盘后核验。
4. Keys312/Keys1930/Keys3/Keys11/Keys7low/Keys13 等其它 Keys 组的成果（BRIEF §6）若发布
   证书，同标准核验；本报告目前只覆盖已落盘部分。
5. 冻结"联合返流引理"/"Compose.Forest 记账"为前轮已签基线，本轮未重证；只核其在
   本轮实例化中的使用正确性（素数、整除、指数、覆盖、严格不等式）。

## 10. 复验入口

```
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/V/VerifyAll.py [--fast]
```
`V/VerifyAll.py` 依次运行：基线重建 → 引理 I → 1/f 余集 → 1/f 窗口（默认含抽样，--fast 跳过）
→ Keys1930（证书存在时）→ Keys11/712/Batch（脚本存在时）。任一失败非零退出。
单独入口：`V/VerifyBaseline.py`、`V/ScanIndep.py`、`V/CapacityIndep.py --part R|W`、
`V/Keys1930Indep.py`、`V/Keys11Indep.py`（待发布）。
作者侧回放（非独立）：`DualKeyBreakthrough2400/Verify.py`、`DualKeyBreakthrough2400/V/Verify.py`、
`Theory/VerifyTheory.py`、`Keys1930/Verify1930.py`、`Keys11/Verify11.py`。
