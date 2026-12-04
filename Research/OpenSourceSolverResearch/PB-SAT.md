# PB/SAT：独立证书与跨键冲突复用

**建议：先用精确算术核生成一个有限松弛，再用一次性 CNF + CaDiCaL/LRAT 做端到端小试；只有测到 CNF 编码膨胀、PB 明显更紧凑时，再上 RoundingSat/VeriPB（优先加 CakePB 复验）。** 求解器是可替换的证书生产者，不是算术预言机。跨键默认只移植可重新验证的事实和带完整守卫的 nogood；不把局部 learned clause、SAT 输出或证书片段直接记入研究账本。没有在真实 frontier 上求解或关闭任何节点。

## 1. 上游源码、测试、许可

查读了五个上游的实际 Git 检出；以下链接钉住审阅版本。测试源码与本地运行分开标注。

| 项目 / 审阅版本 | 源码与测试证据 | 许可及用途 |
|---|---|---|
| **RoundingSat** [`d4edbf7`](https://gitlab.com/MIAOresearch/software/roundingsat/-/tree/d4edbf7908a9bb951fd181940919e0f3ac7ab1ee) | 原生 0–1 cutting planes、任意精度整系数、可选 SoPlex；[CMake](https://gitlab.com/MIAOresearch/software/roundingsat/-/blob/d4edbf7908a9bb951fd181940919e0f3ac7ab1ee/CMakeLists.txt) 支持 `-Dsoplex=OFF`。[`Logger.cpp`](https://gitlab.com/MIAOresearch/software/roundingsat/-/blob/d4edbf7908a9bb951fd181940919e0f3ac7ab1ee/src/Logger.cpp#L45) 实际写 **PBP 2.0**；且 decision UNSAT、optimization BOUNDS 和 bailout NONE 是三种不同结论。上游 [`test/run_tests.sh`](https://gitlab.com/MIAOresearch/software/roundingsat/-/blob/d4edbf7908a9bb951fd181940919e0f3ac7ab1ee/test/run_tests.sh) 用 CNF/OPB SAT/UNSAT、任意精度、优化模式和 VeriPB；该脚本使用旧 checker 参数，不能当作新版 CLI/门禁直接搬用。 | [MIT 型文本](https://gitlab.com/MIAOresearch/software/roundingsat/-/blob/d4edbf7908a9bb951fd181940919e0f3ac7ab1ee/LICENSE)，含 MiniSAT 声明；分发可执行文件另核对构建实际引入的 Boost、SoPlex 等许可，试点关闭 LP。不必为仓库接受证明而链接它。 |
| **VeriPB** [`fec3e4c`](https://gitlab.com/MIAOresearch/software/VeriPB/-/tree/fec3e4c9f58e551642c2d9fa26ed915837064be7) | Rust workspace，Cargo 包为 3.0.2（MSRV 1.92）；[规则/格式](https://veripb.org/overview.html) 含 `pol`、`rup`、`pbc`、`red`、`dom`，支持 OPB 和 CNF。读到的[集成测试](https://gitlab.com/MIAOresearch/software/VeriPB/-/blob/fec3e4c9f58e551642c2d9fa26ed915837064be7/tests/integration.rs) 按 v2/v3 和正确/错误分组，对 check / elaborate 各试一次；成功的 elaboration 还复验 kernel 格式并调用 `cake_pb` / `cake_pb_cnf`（取决于公式格式）。这是 v2 兼容证据，**不是**所有 RoundingSat 日志都已与该对固定版本互通的证据。 | [MIT OR Apache-2.0](https://gitlab.com/MIAOresearch/software/VeriPB/-/blob/fec3e4c9f58e551642c2d9fa26ed915837064be7/README.md#license)。Rust checker 可做独立复验；[CakePB](https://gitlab.com/MIAOresearch/software/cakepb) 复验 elaborated kernel proof，降低对 elaborator 的信任，但不证明 OPB 编码忠实于数论。 |
| **CaDiCaL** [`e4d9bd9`](https://github.com/arminbiere/cadical/tree/e4d9bd93af444c6575a908a24da2c4130cb2a1c7) | 本地 Release 构建报告 **3.1.0**；直接 `--lrat --no-binary`，另有 [`Tracer`/`conclude`](https://github.com/arminbiere/cadical/blob/e4d9bd93af444c6575a908a24da2c4130cb2a1c7/src/cadical.hpp#L899-L974)，证明追踪应在增加原始子句前启用；`assume`/`failed` 和增量结论可发现 core，但不直接产生可跨键加载的独立事实。WSL Ubuntu 中以 LF 重新检出后 `./configure; make -j4; make test` 退出 0；20 API、236 trace、1000 model-based traces 全通过；toy 另用 [`lrat-trim.c`](https://github.com/arminbiere/cadical/blob/e4d9bd93af444c6575a908a24da2c4130cb2a1c7/test/cnf/lrat-trim.c) 编译独立进程回放。 | [MIT](https://github.com/arminbiere/cadical/blob/e4d9bd93af444c6575a908a24da2c4130cb2a1c7/LICENSE)；检查程序与 solver 分开运行，但同一上游携带的 checker 并不因此变成形式验证实现。 |
| **EmptyHexagonLean** [`d7f798f` / ITP artifact](https://github.com/bsubercaseaux/EmptyHexagonLean/tree/d7f798ffc8deabc2f3ca1ae36e92e0250e57c205) | [论文](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITP.2024.35) 的可借鉴点是拆开「数学反例 → 可满足赋值」「CNF 求解」「外部证书检查」。源码 [`TheMainTheorem.lean`](https://github.com/bsubercaseaux/EmptyHexagonLean/blob/d7f798ffc8deabc2f3ca1ae36e92e0250e57c205/Lean/Geo/Hexagon/TheMainTheorem.lean#L26-L54) 明写 `unsat_6hole_cnf` 为 axiom，`#print axioms` 还列 `mathlibSorry`；不可读成这个固定提交在 Lean 内消费了 30 点的大证书。测试入口：`lake build`、`#guard_msgs` 的公理审计、`lake exe encode hole 3 3` / `4 5` / `5 10` 小 CNF、`final_experiment` 的 CNF/ICNF 与 cover 材料。未本地复跑 Lean 或 30 点大实例。 | [Dagstuhl 软件 artifact](https://drops.dagstuhl.de/entities/artifact/10.4230/artifacts.22467) 的许可元数据是 **Apache-2.0**；论文是 **CC BY 4.0**，不是源码许可。固定 Git 树未见根 LICENSE，GitHub repo 元数据也未识别；若以后 vendoring，应锁到该登记 artifact、保留出处、另核第三方文件和通知，不能假定其他 Git 分支或数据都同许可。 |
| **lrat-catcher** [`ae17e8a`](https://github.com/leansolving/lrat-catcher/tree/ae17e8a3475345e87cb0f2e183cb3ce65fb263ab) | [论文 v2](https://arxiv.org/html/2607.00815v2) 与源码 [`Reflect`](https://github.com/leansolving/lrat-catcher/blob/ae17e8a3475345e87cb0f2e183cb3ce65fb263ab/LRATCatcher/Reflect.lean)、[`StreamImport`](https://github.com/leansolving/lrat-catcher/blob/ae17e8a3475345e87cb0f2e183cb3ce65fb263ab/LRATCatcher/StreamImport.lean)、[`Cover`](https://github.com/leansolving/lrat-catcher/blob/ae17e8a3475345e87cb0f2e183cb3ce65fb263ab/LRATCatcher/Cover.lean) 给出从 CNF/LRAT 到 Lean `Unsat` 定理，以及分块、检查快照、cover 合成。固定 Lean 4.36.0，无 Mathlib 依赖；测试脚本包括 `ReflectTest`/`KernelTest`/`CoverTest`、`RatTest`、`FactorTest`、`StatementFidelityTest`、流入负例及 FIFO。默认模式信任 Lean 编译器（`native_decide`）；stream 的 unsafe IO 单边接受特性还依赖审计及负面测试。小实例可试 `lrat_reflect_cnf +kernel`，另做项目自己的 `#print axioms` allowlist，不能把任意用户项本身携带的公理误判为已消除。未本地执行 Lean 套件。 | [MIT](https://github.com/leansolving/lrat-catcher/blob/ae17e8a3475345e87cb0f2e183cb3ce65fb263ab/LICENSE)。适合作为可选净室收据/Lean 导入，不建议作为第一个 PB 试点的硬依赖。 |

RoundingSat、VeriPB 的本地互通实测见下文；未运行两者全套上游测试，也未用 CakePB 做本地复验。[VeriPB 官方链接](https://veripb.org/)区分现行 Rust checker 与旧版本；不要把旧 Python 仓库的安装命令和许可混用于当前链路。

## 2. 把求解器放在信任链外

现有 [StudyDec02 复验说明](../../StudyDec02/Readme.md#L16-L27) 和 [f24 证书](../../StudyDec02/F24/Proof.md#L5-L21) 已经用精确状态、已认证的因子与普通最小指数、Euler 分支、严格 `N > 10^2400` 和域尾覆盖。集成应追加一个可选叶型，而不是重写这些义务：

1. **先给出数学方向。** 对节点作用域 `S`，让 `T(S)` 表示满足该键/前缀且 `N≤B` 的真实反例，验证从任何 `T(S)` 可构造 `F_S` 的满足赋值（包含辅助变量）。不要求反方向，因此 SAT 只能给出松弛模型，不是反例；UNKNOWN、资源不足或未识别 proof 结论一律不封。域省略必须由尾证、支撑矛盾或显式“other”覆盖。把「未证明某素数在支撑里」变成 `¬present(p)`，或者对用尽的候选域偷加 exact-one，都会破坏方向。
2. **生成可验的有限行。** 变量语义用 `(predicate, p, exponent/domain, context-index)`，包括 `present(p)`、阈值/确切指数、Euler 位置和有限选择；布尔冲突用 CNF，确知的覆盖、互斥、容量/债务可以用 OPB。每行有可独立重建的规则和依赖；例如 `e(p)=a ⇒ present(q)` 须验证 `q` 的认证与 `q | σ(p^a)`，在奇完美数的 `σ(N)=2N` 下得出，不进入 discovery 的全分解/候选推断。价下界用整数/有理数及单向舍入：若用 log 权重，只允许在证明核可检查的向下权重与向上容量基础上保留必要条件；不能据显示位数、浮点记账或把相同 compulsory mass 乘两次而封。乘积上界比较用严格 `>`，等于 cap 不封。辅助定义、阈值粒度、指数域和选择性保留的 prime bank 都是模型版本的一部分。
3. **P0 冷复验。** 规范化并从语义 manifest 再生无目标函数的一次性 `formula.cnf`/`formula.opb`，显式加当前假设 units，固定字节顺序；将 `formula_sha256`、语义映射哈希、`scope`、算术核版本/定理表、`B` 与 exact bound 方向、来源 DAG、格式版本、solver/checker 构建提交/二进制哈希与选项、证书哈希、预期结论、checker 回执记入包。不要由 solver 重新写的公式定义被证命题。CNF 路径可先用 CaDiCaL + lrat-trim，再对小样本用 Lean kernel 路径二验。PB 路径对固定 producer/checker 先做正负互通、验证 `conclusion UNSAT`；禁用跳检、未经证明的 assertions（`a`）等调试规则，不将 checker 的通用“成功”误作 UNSAT，`NONE` 与仅有可推出的 bounds 不过关。高信任版本保存 elaboration，并由 CakePB 在干净进程上按同一 OPB 复验。缓存可以加速发现，接受需在无网络、无缓存依赖时复现。
4. **合成责任不能交给叶 checker。** 每个叶的范围、覆盖与 tails 由算术核或 Lean 另外检查。覆盖关系是 `F ⊨ ∨_i cube_i`，可用 `F ∧ ∧_i ¬cube_i` 的 UNSAT 证书（或直接检查合法整数域的 partition + 严格尾）；叶证分别是 `F∧cube_i` UNSAT。重叠 cube 可证明 cover，却不能被重复算作 ledger 进度。预处理若只给 `Unsat(F′) ⇒ Unsat(F)`，必须把这条 transfer 对应到同一 `F,F′`；不能读取求解后的内部子句当作数学真理。第一版仅保留现成的 OR/AND/域尾逻辑，checker 只提供一个指定叶的结论。

建议先对人工 toy 及一个历史已封的低阶分支做双跑（而非直接替换开节点）；对真 frontier 的试验另作预注册，分组按键避免同一森林家族跨训练/验证泄漏。基线依次为冷算术、冷算术+全新 solver、同预算增量/导入；记实际新闭合的非重叠叶、证明字节、验算峰值/CPU/wall、证书构建失败与超时、共享拒绝原因及覆盖重验成本。账本以冷复验成功为唯一推进条件。

## 3. 跨键复用规则

设稳定公共语义数据库为 `F`，donor 的局部事实为 `D`，当前前缀为 `A`。一个 `F ∧ D ∧ A` 的独立 UNSAT 证书，仅推出 `F ⊨ ¬(D∧A)`（将参与的 `D` 写为守卫或显式稳定谓词），**不能**把 `F∧D∧A` 的局部冲突直接当作 `F ⊨ ¬A`。推荐世界分三层：

* **无条件事实**：可在目标复验的算术恒等、认证质数/整除、全局 Euler 必要条件；包括带明确完整前件的普通 `p^a→q` 规则。转交原始可验证证据而非带键的结论。跨键同名变量须同语义，不允许因变量编号相同、质数同为“第 1 根”或同有 f=24 就合并。排除的指数域、所有权和重复质量计价尤其容易从 donor 泄漏。
* **参数化事实 / guarded nogood**：保留实际需要的守卫 `G`，独立证明 `F ∧ G` UNSAT（或复验目标 `F_target ∧ G`），存 `clause = ∨_{g∈G} ¬g`、scope class、语义重映射、算术前提支持集、`base_hash` 和证明 DAG。键选择器 `s_k` 可编码为 `¬s_k ∨ C_k`，不等价于把 `C_k` 加到全局。接收时重建语义并用其前缀证明 `G` 或保留整条 guarded clause；对于不同基线，必须逐条验证来源前提在 target 可成立（最快白名单是目标包含同一已验 `F`），或重新产生目标证书。超出 bit budget 只作候选。用 `failed`、proof core 或 MUS 缩守卫时，每次删守卫后都要冷验；对 v23 先采用从头跑 `F∧G`，比拼接 trace 稳妥。
* **仅发现提示**：无证 learned cuts、RAT/`red`/`dom` 的一般加强、solver 状态、求解器重编号后的 extension 变量、局部 owner/价格/隐藏 optimizer cut、以及没有打开 proof 依赖闭包的快照。**RAT 不保证逐条蕴涵**：例如对空 CNF 添加新变量单位 `z` 可以 vacuously RAT 且保持可满足，但空 CNF 不蕴涵 `z`；目标若还有 `¬z`，不加守卫地移植立刻错误制造 UNSAT。lrat-catcher [presolve 说明](https://github.com/leansolving/lrat-catcher/blob/ae17e8a3475345e87cb0f2e183cb3ce65fb263ab/README.md#L376-L394) 保护的是方向性 refutation transfer，不是把全部 `F′` 子句发给任意目标。PB strengthening/logger 中的变换亦需校对这一点。内部 learned clauses 可当 seed，在接收方语义下重新证明；不能按数组偏移重贴 LRAT 句号 ID。

实用 cache 入口：用语义版本、规则支持哈希、标准化 guard 及其证明去重，先简单做 guard 满足/子集检查；将「共享证书的引用计数」与「新闭合叶计数」分开。DAG 拒绝环、缺失依赖、自我前提、版本不匹配或接受域缩窄；基础变更时不拿旧 `base_hash` 为语义蕴涵背书。真实 [f=8 移植案例](../../StudyDec02/Readme.md#L22-L22) 是可借鉴先例：只转移当前图可达且合格的边，目标端重新计算，而不是转移 donor 的 floor。

## 4. 数论 toy：跨键安全与拒绝路径

使用 [原有 f=1 的 abundance 推理](../../StudyDec02/Readme.md#L20-L20) 的同一组素数，不冒充真实 keyed shard。变量 `a,b,c,d,x,y`（依次 DIMACS 1..6）表示 `v₅=2`、`v₃≥2`、`v₁₁≥2`、`v₃₁≥2`、donor 守卫、target 守卫。对奇完美数，`a⇒d`：`σ(5²)=31`，故 `31 | σ(N)=2N`，而 31 ≡ 3 (mod 4)，不能占 Euler 槽，故其正指数至少为 2。不能将 `a` 误记为 `v₅≥2`。数论冲突行是严格精确的：

`σ(3²)/3² · σ(5²)/5² · σ(11²)/11² · σ(31²)/31² = 572299/281325 > 2`，分子与两倍分母差 `9649`。由于各素数丰度因子随指数递增并可乘，四个阈值不能同时成立。`x⇒c` 和 `y⇒c` 是不同键分别证明同一个阈值的抽象。

```text
p cnf 6 4
-1 4 0
-1 -2 -3 -4 0
-5 3 0
-6 3 0
```

| CNF 附加 units | 精确枚举模型数 / CaDiCaL | 独立 LRAT 回放 |
|---|---|---|
| 无 | 26 / SAT (10) | 不验 UNSAT |
| `a,b,x` | 0 / UNSAT (20) | lrat-trim `s VERIFIED` (20)，42 字节 |
| `a,b,y` | 0 / UNSAT (20) | 同上，42 字节 |
| `a,b,c` | 0 / UNSAT (20) | 同上，28 字节：单独验成可复用的 `¬a∨¬b∨¬c` |
| `a,b` | 1 / SAT (10) | 用上一行 `guard.lrat` 错配此 CNF → 拒绝 (1) |
| `a,b,¬c` | 1 / SAT (10) | 正面反证该 guard 不能去掉 `c` |

最后两例的唯一模型是 `(1,1,0,1,0,0)`，不是奇完美数候选。若接收方只有 abundance 事实，不能跳过 `σ(5²)` 的蕴涵核查；其可复用的是原 abundance 四元 nogood，不是直接删去 `d` 的三元式。本试验不测性能，也没有将 donor LRAT 文件直接贴到 target：复用的是可证明的同一语义 nogood，目标也独立冷验。

归档：[Toy.py](PBSAT/Toy.py) 以标准库重建并逐字节核对 [donor CNF](PBSAT/donor.cnf)、[target CNF](PBSAT/target.cnf)、[guard CNF](PBSAT/guard.cnf)、[去守卫 CNF](PBSAT/unsafe.cnf)，并可用 `--checker /path/to/lrat-trim` 复验对应的 [donor LRAT](PBSAT/donor.lrat)、[target LRAT](PBSAT/target.lrat)、[guard LRAT](PBSAT/guard.lrat) 以及错配拒绝；已从仓库内归档冷跑通过。下面是在临时目录复造同一实验的方法；`cadical` 和 `lrat-trim` 来自上表提交。

```python
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from math import prod
r = prod(Q(1 + p + p*p, p*p) for p in (3, 5, 11, 31))
assert r == Q(572299, 281325) and r > 2
F = [(-1, 4), (-1, -2, -3, -4), (-5, 3), (-6, 3)]
cases = dict(base=(), donor=(1,2,5), target=(1,2,6), guard=(1,2,3),
             unsafe=(1,2), no11=(1,2,-3))
counts = []
for name, units in cases.items():
    f = F + [(i,) for i in units]
    models = [t for t in product((0,1), repeat=6)
              if all(any(t[abs(i)-1] == (i > 0) for i in c) for c in f)]
    counts.append(len(models))
    print(name, len(models), models[:1])
    text = f'p cnf 6 {len(f)}\n' + ''.join(' '.join(map(str,c))+' 0\n' for c in f)
    Path(name+'.cnf').write_bytes(text.encode('ascii'))
assert counts == [26,0,0,0,1,1]
```

```sh
cc -O2 /path/to/cadical/test/cnf/lrat-trim.c -o ./lrat-trim
# 20 = UNSAT / VERIFIED, not a generic tool failure.
for n in donor target guard; do
    rc=0; cadical -q --lrat --no-binary "$n.cnf" "$n.lrat" || rc=$?
    test "$rc" = 20 || exit 1
    rc=0; ./lrat-trim "$n.cnf" "$n.lrat" || rc=$?
    test "$rc" = 20 || exit 1
done
rc=0; ./lrat-trim unsafe.cnf guard.lrat || rc=$?
test "$rc" = 1
```

### PB 互通对照

同一 WSL 环境从上表固定提交构建 RoundingSat（Release / `-Dsoplex=OFF`）与 VeriPB 3.0.2（Rust 1.92 / `cargo build --locked --release --bin veripb`）。RoundingSat 的三个 CNF toy 日志（每份 211 字节）以及下面带权 OPB 的 PBP v2 日志（170 字节）均由 VeriPB 检查并 elaboration，且用 VeriPB 重放得到同一个 `s VERIFIED UNSATISFIABLE`；带权 elaborated proof 为 184 字节。RoundingSat 在这些 UNSAT 返回 **0**，和 CaDiCaL 的 20 不同。这里实际对照了不同 producer/checker；elaborated proof 复查仍是同一 VeriPB，不计作 CakePB 的独立 kernel 验证。

```text
* #variable= 2 #constraint= 2 #equal= 0 intsize= 4
2 x1 3 x2 >= 4 ;
1 ~x1 >= 1 ;
```

固定 RoundingSat 的 [OPB header parser](https://gitlab.com/MIAOresearch/software/roundingsat/-/blob/d4edbf7908a9bb951fd181940919e0f3ac7ab1ee/src/parsing.cpp#L219) 实测拒绝缺 `#equal`、`intsize` 的二字段 header；规范生成器要固定这种细节。将上述第一行不等式仅改为 `>= 3`，`x1=0,x2=1` 即是 SAT（大小、变量编号与行数均不变）；用原 RoundingSat 日志检查修改版，VeriPB 在 proof 第 5 行以 RUP 不成立拒绝（退出 1），不是单靠 header/hash 差异。

```sh
roundingsat --verbosity=0 --proof-log=weighted.pbp weighted.opb
veripb weighted.opb weighted.pbp --force-checked-deletion --elaborate weighted.elab.pbp
veripb weighted.opb weighted.elab.pbp --force-checked-deletion
# weighted-sat.opb 只有不等式右端改为 3，预期 checker 退出 1。
veripb weighted-sat.opb weighted.pbp --force-checked-deletion
```
