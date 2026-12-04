# 精确下界与混合求解：SCIP、VIPR、Glasgow、Pumpkin 调研

**结论。** 保留本仓的数论状态机与规范分片。V23 的浮点 LP 和路障计算宜作为**候选生成器**；封闭节点的权力交给独立的整数/有理数 checker。第一阶段优先迁移 SCIP 的「快求解→安全重估→必要时精确回退」、VIPR 的「组合证据→解除假设」；从 Glasgow 和 Pumpkin 借用「按需生成 / 离线补全 / 独立重放」而非把 σ 链强行编译到图模型或普通 CP 模型。当前 [2400 状态](<../../Documentation/CurrentStatus2400.md#L3-L10>) 的未闭合域不因本实验改变，本文没有新增完整键或分片。

## 1. 上游取证：源码、覆盖、数学和许可证

四个上游均在临时目录实际浅克隆，`git rev-parse HEAD` 确认以下锚点。只运行了 VIPR 串行 checker 和本仓算术 toy；未运行 SCIP/Glasgow/Pumpkin 全套测试，不把源码中注册的测试当成本次的通过记录。

### SCIP：精确 MIP 不是全程慢速有理单纯形

- **源码：** [`ba7d044e`](https://github.com/scipopt/scip/tree/ba7d044e2584edaf61e713f486629063f963f18e) 的 [`SCIPlpExactComputeSafeBound`](https://github.com/scipopt/scip/blob/ba7d044e2584edaf61e713f486629063f963f18e/src/scip/lpexact_bounding.c#L2303-L2415) 接收浮点 LP；按配置和状态轮换 bound shift（Neumaier–Shcherbina）、project-and-shift、exact LP，也可处理不可行性证明请求；不能得到证明时设置错误或退出，不认领数值界。其思想对应 Steffy–Wolter 的 [Valid Linear Programming Bounds for Exact Mixed-Integer Programming](https://doi.org/10.1287/ijoc.1120.0501)：利用变量界补偿不完美的近似对偶，而非假定等式恰好成立；project-and-shift 是较强的后备。本仓第一版不必复刻精确基重建。
- **测试：** [`check/testset/exact.test`](https://github.com/scipopt/scip/blob/ba7d044e2584edaf61e713f486629063f963f18e/check/testset/exact.test) 列出 11 个实例，含 `flugpl_rational.mps`、`Side-coeftest.lp`、`stein27_inf.lp` 和 PB 实例；[`exact-projshift.set`](https://github.com/scipopt/scip/blob/ba7d044e2584edaf61e713f486629063f963f18e/check/coverage/settings/exact-projshift.set) 选择 `exact/safedbmethod=p`，覆盖设置另有 exact-LP 与默认变体。测试思路可迁移为「强制各回退路径 + 对同一冷模型独立验证」，而非仅跑默认路径。
- **证书与界限：** [源码内 EXACT 文档](https://github.com/scipopt/scip/blob/ba7d044e2584edaf61e713f486629063f963f18e/doc/xternal.c#L8302-L8328) 要求在读模型前开 `exact/enable`（或调用 API），构建需 GMP/Boost/MPFR 与如 SoPlex 的 exact LP 后端；`certificate/filename` 启用证书，默认切割分离会产生需经 `viprcomp` 完成的证书。Eifler–Gleixner 的 [安全 GMI 数学与证书](https://arxiv.org/html/2303.12365v1#S2) 同样强调定向舍入、模型数据的方向、以及后置可核验证书。用 SCIP 绝不能自动证明原始数论模型被正确放松。
- **许可证：** 此快照根 [`LICENSE`](https://github.com/scipopt/scip/blob/ba7d044e2584edaf61e713f486629063f963f18e/LICENSE) 为 Apache-2.0；第三方子目录和 exact 构建依赖另审，不沿用旧版本的总体许可判断。

### VIPR：对有理模型作独立推导，接口不等于数论翻译证明

- **源码与数学：** [`99eec197`](https://github.com/scipopt/vipr/tree/99eec197a49b2bd9ad33c1f4c7afabe93caa6511) 的 [串行 `viprchk.cpp`](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/code/viprchk.cpp#L55-L86) 用 `mpq_class` 稀疏向量；[v1.1 规范](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/cert_spec_v1_1.md) 定义 `lin` 的符号相容线性组合，`rnd` 的整数舍入，`asm` 的局部假设，`uns` 的互补整数分支解假设和 `sol` 的已验证可行解截断。`RTP infeas` 需无未解除假设的矛盾；最小化的 `RTP range L inf` 可只证明目标下界。见 Cheung–Gleixner–Steffy 的 [IPCO 2017 数学依据](https://doi.org/10.1007/978-3-319-59250-3_13)。`lin weak/incomplete` 只给补全器用，完成品才喂给最终 checker。串行实现一旦得到所需的无假设结论即[提前成功返回](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/code/viprchk.cpp#L1121-L1143)，故 canonical 模型与目标须另外绑定，若要禁止尾随数据也由外层校验。
- **测试：** [`examples/infeasbb.vipr`](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/examples/infeasbb.vipr) 用两组 `asm/lin` 和 `uns` 闭合；[`cg.vipr`](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/examples/cg.vipr) 提供最优值范围；CI 的 [Debug/Release 配置](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/.gitlab-ci.yml#L36-L52) 实际脚本只构建，不能据此声称跑过 fixtures。下文列本次实际执行结果。
- **许可证：** 锚点没有根级 LICENSE；[`viprchk.cpp` 文件头](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/code/viprchk.cpp#L1-L24) 是 MIT 式许可，必须保留版权与许可通知；[`CMakeConfig.hpp.in` 文件头](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/code/CMakeConfig.hpp.in#L1-L22) 则沿用 PaPILO 的 LGPL-3.0-or-later 声明，不能概括为整个树均 MIT。优先外置或独立按数学规范实现，分发前逐文件与依赖审查。

### Glasgow Subgraph Solver：按需物化有解释的领域推理

- **源码与数学：** [`01ef6cae`](https://github.com/ciaranm/glasgow-subgraph-solver/tree/01ef6caec4dbf0ef0206689d769f0b67aacd38b5) 的 [`HomomorphismProofs`](https://github.com/ciaranm/glasgow-subgraph-solver/blob/01ef6caec4dbf0ef0206689d769f0b67aacd38b5/gss/innards/homomorphism_proofs.cc#L55-L88) 把 supplemental 证明按前件登记，首次使用才物化，持久的结果放 level 0，再恢复搜索层。[IJCAI 2020](https://ijcai.org/proceedings/2020/158) 给出图邻接/单射到 PB 的编码及用 cutting planes 解释度、路径等推理；对应 [`emit_model`](https://github.com/ciaranm/glasgow-subgraph-solver/blob/01ef6caec4dbf0ef0206689d769f0b67aacd38b5/gss/innards/homomorphism_proofs.cc#L842-L892)。[日志说明](https://github.com/ciaranm/glasgow-subgraph-solver/blob/01ef6caec4dbf0ef0206689d769f0b67aacd38b5/dev_docs/proof-logging.md) 分开 OPB 模型/PBP 证明、完整/部分枚举；`--staged` 可在 level-0 边界才建昂贵 supplemental，证明模式限制并行、clique 捷径等特性。较强结论的主体可共享；其有效性与依赖范围不能省略。
- **测试：** [CMake 用例](https://github.com/ciaranm/glasgow-subgraph-solver/blob/01ef6caec4dbf0ef0206689d769f0b67aacd38b5/src/CMakeLists.txt#L47-L199) 在有 VeriPB 时注册 loopy/loopless、SAT/UNSAT、完整/部分计数、supplemental、local injectivity 和随机证明 sweep；[driver](https://github.com/ciaranm/glasgow-subgraph-solver/blob/01ef6caec4dbf0ef0206689d769f0b67aacd38b5/test-instances/verify_proof.bash#L30-L47) 先检查 solver exit，再查 verifier 输出含 `VERIFIED`。本仓只借用覆盖思路；验收须比较预期结论和模型，不应只 grep 一个子串。
- **许可证：** 根 [`LICENCE`](https://github.com/ciaranm/glasgow-subgraph-solver/blob/01ef6caec4dbf0ef0206689d769f0b67aacd38b5/LICENCE) 为 MIT；外部 VeriPB/CakePB 是独立项目，不随之继承。

### Pumpkin：scaffold、补全、独立 checker 分层

- **源码与数学：** [`c2bc1415`](https://github.com/consol-lab/pumpkin/tree/c2bc1415d95bc83385c71ed9855c1fb5e859519d) 为 Rust lazy-clause-generation CP。 [`ProofLog::cp/log_inference`](https://github.com/consol-lab/pumpkin/blob/c2bc1415d95bc83385c71ed9855c1fb5e859519d/pumpkin-crates/core/src/proof/mod.rs#L48-L147) 可选 propagation hints，记录 premises、consequent、约束 tag 和 inference label；[`drcp-format`](https://github.com/consol-lab/pumpkin/blob/c2bc1415d95bc83385c71ed9855c1fb5e859519d/drcp-format/src/lib.rs#L168-L219) 区分 inference、deduction/nogood 与终局。 [CP 2024 多阶段证明](https://doi.org/10.4230/LIPIcs.CP.2024.11) 将运行时的精简 scaffold 在后处理中重建与裁剪，最终交给 checker；[CP 2026](https://doi.org/10.4230/LIPIcs.CP.2026.24) 是 FlatZinc/DRCP 的形式核验工作，可接独立的 [`fzn-drcp-check`](https://github.com/ConSol-Lab/fzn-drcp-check)。这里的形式保证并不覆盖 OPN 数论→FlatZinc 模型翻译或任意自定义推理，也不要把同树的 Rust 测试 checker 混称为该外部形式 checker。
- **测试：** [`process_scaffolds.rs`](https://github.com/consol-lab/pumpkin/blob/c2bc1415d95bc83385c71ed9855c1fb5e859519d/pumpkin-proof-processor/tests/process_scaffolds.rs#L28-L91) 从 `.fzn` 与压缩 scaffold 生成完整 DRCP，部分 fixture 检查 nogood 严格减少，再运行 `pumpkin-checker`；checker 单列[正例](https://github.com/consol-lab/pumpkin/blob/c2bc1415d95bc83385c71ed9855c1fb5e859519d/pumpkin-checker/tests/valid_test_cases.rs)与[坏证书](https://github.com/consol-lab/pumpkin/blob/c2bc1415d95bc83385c71ed9855c1fb5e859519d/pumpkin-checker/tests/invalid_test_cases.rs)。迁移价值：把快速的选择过程留在 Runtime，难的解释离线补完，只有后者可以触发闭合；补全失败可回到开放状态。
- **许可证：** 根 README [明确二选一](https://github.com/consol-lab/pumpkin/blob/c2bc1415d95bc83385c71ed9855c1fb5e859519d/README.md#L223-L230)：[MIT](https://github.com/consol-lab/pumpkin/blob/c2bc1415d95bc83385c71ed9855c1fb5e859519d/LICENSE-MIT) 或 [Apache-2.0](https://github.com/consol-lab/pumpkin/blob/c2bc1415d95bc83385c71ed9855c1fb5e859519d/LICENSE-APACHE)。另行审计外部 checker、依赖、实例数据。本文不 vendoring 任何源码。

## 2. 给 V23 的可严格重算的下界

### 2.1 信任边界及定向数据

V23 的 [`check_state_lp_contradiction`](<../Session20261122/Cpp/ProofTreeV23.cpp#L512-L564>) 读取浮点版 affine dual/gain 并用经验余量；[路障回退](<../Session20261122/Cpp/ProofTreeV23.cpp#L861-L922>) 已有需求驱动的 residual 增强。该架构可留，但经验 `eps` 与在不明精度的 `log` 结果上调用 `nextafter` 不是可重放的对数包围证明。另外 [`get_sigma_fact`](<../Session20261122/Cpp/ProofTreeV23.cpp#L275-L339>) 把 `mpz_probab_prime_p>0` 的剩余量作为素数项；checker 若要用「该量为素数」必须验证素性证书，否则只用可证整除/GCD/试除下界，不把 probable 当 proof。文件中 cutoff product 的[加载](<../Session20261122/Cpp/ProofTreeV23.cpp#L210-L223>) 只检查加载成功及非平凡；独立回放必须检查乘积来源完整性（确定性筛、固定规格及重建校验），不能仅相信文件名、哈希或 producer 的 `composite` 标签。

对目标 \(N\le B=10^{2400}\) 固定节点 \(s\)。如果账本约定严格 \(<B\)，同一个剪枝条件仍安全。已入账组件的 log-size 下界用 \(K^-\)，log-abundancy 上界用 \(H^+\)。令剩余丰度需求 \(D=\max(0,\underline{\log 2}-H^+)\)，剩余预算用 \(U=\overline{\log B}-K^-\)；\(c^-\le c\) 是剩余成本，\(h^+\ge h\) 是剩余贡献。**一项只能被收费一次**：已收费 prime 从候选组移除；未定指数的强制 prime 仍在剩余模型中，用恰一组约束；若另计复合 divisor 的 log-size，需明确它和已收费成分及剩余选项互不冲突，或者采用另一个单独下界而非相加。安全起步可从 LP 的 \(K^-\) 忽略所有未完全解释的 residual 成本。

- 有限选项可用 \(a_\min\underline{\log q}\)、\(\overline{\log(q/(q-1))}\)；对有严格指数上界的分箱可改用精确 \(\sigma(q^{a_\max})/q^{a_\max}\) 的 log 上界。只在已验证的素性、Euler 模 4 及 σ 整除事实下删除选项。质因数强制用 \(\sigma(N)=2N\) 的奇素数估值；对未选定指数的支路先验证整除关系对其**整个**指数类成立（如 \(a+1\mid e+1\)），不能用单个代表指数替整类。覆盖 \(p^e\mid N\) 的分支可用整数幂比较，不需要用浮点 `log` 截断指数域。
- 用现有 [算术设计](<../Session20261122/Reports/CertifiedRoadblockDual.md#L41-L54>) 的 dyadic 定点包围，位数写进证书版本。自实现时将有理 \(n/d\) 作整数二次幂归约到 \([1,2]\)，\(z=(n-d)/(n+d)\)（式中 \(n/d\) 为归约后），用正项展开 \(2\sum_{k=0}^{m-1}z^{2k+1}/(2k+1)\)，尾项不超过 \(2z^{2m+1}/((2m+1)(1-z^2))\)，每个算式作整数上下舍入；亦可用有明确定向舍入的 MPFR，独立重放不复用 producer 的 `libm`。纯乘积比较（尺寸、已知 abundancy 直接 >2）应优先整数算法。残差因子个数可用整数除法求 \(\lfloor\log_t R\rfloor\)；若已证每个因子至少 \(t\)，不需猜测分解即可用次数乘 log 上界。空/零成本、无空位、已过预算与端点相等要单列测试。
- 有限表外必须留尾部。若遗漏普通素数 \(p\ge t>1\)，记 \(h_t^+=\overline{\log(t/(t-1))}\)，给它实际 log-abundancy 单位成本 \(\kappa=2\underline{\log t}/h_t^+\)（非负）。因为 log-size 至少 \(2\log t\) 且贡献至多 \(h_t^+\)，允许非负连续尾贡献 \(z\) 以 \(\kappa z\) 收费并给 \(z\) 的 abundancy 系数为 1，是对所有遗漏普通素数的放松。若 Euler 未占，另放入最多一份尾 Euler，成本 \(\underline{\log t}\)、贡献上界 \(h_t^+\)，与有限 special 共槽；若已占则不得重复收费已计入 \(K^-\) 的组件。任何匿名桶精化必须验证所有具体值仍映入某桶及无重复核算。[本仓 roadblock 双流推导](<../Session20261122/Reports/CertifiedRoadblockDual.md#L8-L26>) 给出较轻的专用证书。

### 2.2 从任意候选对偶重估，非最优也可剪

把有限模型写成 \(\min (c^-)^T x\)，\(Ax\ge b\)、\(\ell\le x\le u\)。变量非负；预算作为比较门槛。Abundancy 行为 \((h^+)^T x\ge D\)，\(\le\) 行乘以 -1 统一方向，等式可拆两行。对于任意有理数 \(y\ge0\)，令 \(r=c^- - A^Ty\)，则

\[
L(y)=b^T y+\sum_j \min(r_j\ell_j,r_j u_j)\ \le\ (c^-)^T x.
\]

理由是 \((c^-)^Tx=y^TAx+r^Tx\) 且逐项取区间最小值。\(u_j=+\infty\) 时，如 \(r_j<0\)，该候选只给 \(-\infty\)；尤其尾部有 \(r_z=\kappa-\mu\) 时要求 abundance 乘子 \(0\le\mu\le\kappa\)（无其它含该变量的行）。不能用有限表界把无限尾的负约化成本吞掉。**不要把同一个组的盒惩罚与组惩罚都相加：** 若组约束未 dualize，可直接取 disjoint simplex 的组最小值。可选组选 \(\min(0,\min_{i\in I_q}r_i)\)，恰一组选 \(\min_{i\in I_q}r_i\)，禁用/已收费组不进入；强制空组需另有覆盖证书才可报不可行。跨组 Euler 槽可以单独 dualize，所选乘子以有理重放。旧证书若用盒模型，则 forced/removal 增益必须按那套基罚函数重算，不能把新基罚换进去但保留旧 CSV 增益。详见[现有 forced gain 推导](<../../Documentation/ForcedPrimeDualCuts.md#L14-L51>)。

浮点 LP 解只选择某个 dyadic \(y\)，检查符号、尾部、所有非零约化成本和节点约束后再算 \(L\)。任意有理 \(y\) 都可求证，不靠 rational reconstruction 的近似误差和最优性；候选不过，先加精度或换乘子，再可选 exact LP。**仅当 \(L>U\)** 才按预算终结；\(L=U\) 对非严格预算不能剪。也可验证 Farkas 型证书：把 \((c^-)^Tx\le U\) 放进模型后，对所有原始行/变量界作符号相容的有理组合得到 \(0\ge\epsilon>0\)。VIPR 只验证这个有理模型的行；外层重建同一 canonical model、检查受限输入和模型映射、验证无未解除局部假设。优先使用简洁的 native 界证书，拿 VIPR 当第二独立校验（不要求在线搜索依赖 SCIP/SoPlex）。

## 3. CEGAR 迁移顺序及验收门槛

CEGAR 指反例引导的抽象精化（counterexample-guided abstraction refinement）；此处的‘反例’首先只是松弛模型的可行赋值。以下是从上游设计借鉴并针对 OPN 派生的方案，不声称四个上游都使用 CEGAR。

1. **保留规范分支与完整覆盖。** 以节点的 concrete 域 \(C_s\) 和有限/桶模型 \(A_s\) 为接口，保证每个 \(C_s\) 完成态存在投影在 \(A_s\) 内（且满足当前预算/需求放松）；SAT/可行只给候选，checked infeasible 才封闭。路障门槛 \(b\) 的闭合范围仅是「无新首素数 \(<b\)」的某子域；原父域须再覆盖所有 \(<b\) 的候选及首出现所需的禁用前缀，[原实现的分区注释](<../Session20261122/Cpp/ProofTreeV23.cpp#L943-L960>) 不等价于独立覆盖回执。局部条件、规范根顺序、严格不等号、取值范围和旧分片身份都需按现有账本绑定。
2. **快查与验证分离。** 初始抽象只放已证的存在/指数选项、Euler 槽、abundancy、预算与保守尾。浮点状态 LP / 廉价路障 / 外部求解器统一返回 `proposal`（候选对偶、候选 assignment 或优先细化提示），无需信其 `optimal` / `infeasible` 状态。证书可绑定 schema、目标上界/端点、根与前缀、父状态和域断言、算术精度、排序后的有限选项和尾规格、模型行及目标规范摘要、witness 与引用作用域。独立 checker 从状态及证据重建约束与摘要，不能只验 producer 自报哈希；进程退出非零、异常、超时、格式截断或缺引用一律 fail closed。
3. **精化只排除已解释的代表或整桶。** 反例为松弛模型的 SAT 候选，不必是真 OPN。先问哪条可证条件缺失：比如 exact option \(x_{q,a}\) 使奇素数 \(r^k\mid\sigma(q^a)\)，添加 \(x_{q,a}\le\sum_{j\in I_r:v_r\ge k}x_{r,j}\)（已存在组件按实际上下界处理）；多个供给者需要独立的估值加总，不能把同一强制质因数重复计为不同消费或假设一个质因数只供一源。在一个桶内仅发现一个代表失败时，不得排整个桶；要么证所有具体化都违反（类似 Glasgow 由已建模行推导），要么将它拆成有覆盖证明的子桶并保留余桶。匿名 tail 可按可证的质数数目/区间/GCD 事实提纯，不能为了让模型不可行直接砍掉尾。对单状态有效的 nogood 不可提升为全局；可升格的需清空依赖、digest 包含定理版本和足够的假设。具体化本身超时只保留该开放项。
4. **延迟证据与冷重放。** 已有 lazy residual 可改为按首次消费生成 `scope + lemma digest` 引用，像 Glasgow 一样区分全局可重用和分支内证据；在线只保存像 Pumpkin 的 scaffold，离线补证并裁剪到终局 DAG，所有实际使用的依赖仍须可达且重放。补不出来不准回填 `CLOSED`，也不能删开放前沿。启用顺序是 shadow replay（仅比较）→少量 canonical replay 节点→实际多根试点。旧浮点 `prune` 出现但新 checker 无法证明时，不得把旧结论当回退证明。
5. **试点验收。** 选已闭节点作正控、含残差大尾和 Euler 未占的节点作负控/端点控，再选少量开放域作前瞻；只报告独立闭合覆盖、候选→证书成功率、每种证法的检查耗时/尺寸、质数求证与尾拆分次数、仍开放的分桶，区分节点/整键/分片。至少篡改一次 multipliers、模型行和作用域，删除一条子域、换一份有效但异模型证书，检查不能写入最终账本。建议优先 native exact bounds 与分支覆盖检查，随后才试替换外部 LP 或跨键学习。

## 4. 已执行的小测试与可复现样例

- 本仓 `python Research/Session20261122/Python/RoadblockDualTests.py`：**200** 个穷举实例、**800** 个直接 exact 评估通过；合成 \(b=29\) 的 bound `55.816710071` 小于 witness `56.240146166`，用无限次幂缺口得到 `56.240146166`。这不是对 V23 浮点分支或 2400 全量覆盖的核验。[测试入口](<../Session20261122/Python/RoadblockDualTests.py>)。
- WSL Ubuntu 的 g++/GMP 编译串行 VIPR `g++ -std=c++14 -O2 -DNDEBUG -I<config-dir> code/viprchk.cpp -lgmpxx -lgmp -o viprchk`；临时 config header 定义 `VIPR_VERSION_MAJOR 1`、`VIPR_VERSION_MINOR 1`（同 [CMake 版本](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/code/CMakeLists.txt#L1-L10)，未启 SoPlex），无全套 CMake 构建。实际 `infeasbb` / `paper_eg3` 给出不可行，`cg` 验证 `[1,1]`；`paper_eg3_weak` / `paper_eg3_incomplete` 均非零拒绝（`lin` 后的 incomplete 字段不能作为完成品）。
- 自构 rational toy：二元 \(x,y\)，abundance `2x/5+3y/5 >= 3/5`，预算 `x+y<=1`。Python `Fraction` 穷举的初始抽象仅有 `(0,1)`，它违反 exact chain `y<=x`；加链后穷举无解。将前两行分别乘 `2` 和 `1/5` 恰得 `x+y>=6/5`，对预算 `1` 可剪、对阈值 `6/5` 不可用严格测试剪。`viprchk` 对独立 LP 版本 `RTP range 6/5 inf` 通过（`INT 0`、min `x+y`、预算换成 `x>=0,y>=0`，末行为 `LB G 6/5 OBJ { lin 2 0 2 1 1/5 } -1`）；对下面的不可行证明也通过。

```text
VER 1.1
VAR 2
x y
INT 2
0 1
OBJ min
0
CON 3 0
ABUND G 3/5 2 0 2/5 1 3/5
CHAIN G 0 2 0 1 1 -1
BUDGET L 1 2 0 1 1 1
RTP infeas
SOL 0
DER 1
Z G 1/5 0 { lin 3 0 2 1 1/5 2 -1 } -1
```

- **故障注入实际结果：** `lin` 中 budget 行乘子 `-1→1` 被拒；把 LP 下界和 RTP 一起从 `6/5→5/4` 被拒；不可行证明若把最后常数 `1/5→1/4` **仍接受**，因为先推导出任何假命题即可蕴含其他结论（[实现](https://github.com/scipopt/vipr/blob/99eec197a49b2bd9ad33c1f4c7afabe93caa6511/code/viprchk.cpp#L1665-L1699)），这不是下界校验失败。将最后常数改成 `0` 不再是严格矛盾，此串行构建在失败诊断路径发生 SIGSEGV（未接受，须按异常 fail closed）。把输入预算 `1→9/10` 后 checker 仍接受相应异模型，直接证明验收必须绑定 OPN 节点导出的模型和目标，而不是仅看退出码。样例为合成线性问题，不代表任何 OPN 搜索节点。
