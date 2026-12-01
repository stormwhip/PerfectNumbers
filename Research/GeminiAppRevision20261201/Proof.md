# PerfectNumbers 2400 · 修正证明与 `(7,12)` 双父前缀完整闭合报告（Proof.md）

## 0. 仓库基线、读取文件与全局账本

- **研究仓库**：`https://github.com/stormwhip/PerfectNumbers`
- **实际读取的 `origin/main` 基线提交 SHA**：`92806a8c816ff167037ae42eab876f195b1ebd0e`（`Index Gemini application packet and pending audit`）
- **实际读取的核心仓库文件**：
  - `Documentation/CurrentStatus2400.md`、`Documentation/ResearchProblems2400.md`
  - `Research/GeminiApp20261201/{OriginalProof.md,OriginalVerify.py,Review.md}`
  - `Research/GeminiMorning2400/{Proof.md,Results.json,OpenFrontier.json,Verify.py}`
  - `Research/GeminiMorning2400/Key7x12/{Residual4.json,Verify7x12.py,Certs/PrimeBank7x12.json,Certs/BatchSweep7x12.json,Certs/Shared42x10h*.json}`
  - `Research/GeminiMorning2400/Key11x6/{Summary11x6.json,Verify11x6.py}`
  - `Research/GeminiMorning2400/SharedSubtree/{CrossKeyAtlas.json,SharedSubtreeEngine.py}`
  - `Research/GeminiMorning2400/Key31x268/{Summary31x268.json,Verify31x268.py}`
  - `Research/UnifiedEvening2400/B/Slim/F2.json.gz`、`Research/DualKeyBreakthrough2400/A/Next712/{Compose.py,K712.py}`
- **全局分片账本状态（保持不变）**：
  - 闭合分片：`3037 / 3072`；开放分片：`35`；待证精确键：`42`；单键开放片：`29`；片—键关联：`45`。
  - **本轮全局增量**：新增完整键 **`0`**，新增闭合分片 **`0`**。
  - **本轮精确条件域突破（`(7, 12)` / `P7_I00005`）**：**完整闭合 2 个整父前缀 `42,10,96` 与 `42,10,48`**（各自排尽 `Residual4.json` 中唯一剩余条件格 `42,10,96|4` 与 `42,10,48|16`），使 `(7, 12)` 开放父前缀由 **`55 -> 53`**（已闭合 `459 -> 461 / 514`），剩余精确格由 **`176 -> 174`**。键 `(7, 12)` 与分片 `P7_I00005` 仍保持开放（`NON_CLOSED`）。
- **统一验证入口与实测结果**（纯 Python 标准库，无 `-O`，零浮点）：
  - 仓库模式：`python3 -I -S -B -X int_max_str_digits=0 Verify.py --repo <PerfectNumbers路径>` → **实测 `20.01s` 全部通过**（含 `42,10,96` 2.52s、`42,10,48` 0.12s、`f=196` 粗度 2.36s）。
  - 独立模式：`python3 -I -S -B -X int_max_str_digits=0 Verify.py --standalone` → **实测 `2.48s` 全部通过**。

---

## 1. `(7, 12)` 双整父前缀完整闭合：`42,10,96` 与 `42,10,48`（`VERIFIED_CONDITIONAL`）

### 1.1 双引擎复验的独立性边界透明披露
为遵循“避免把共同依赖误称为完全独立”的验收要求，明确列出本轮两套森林计算引擎的共享与独立部分：
- **共享输入与底层数据**：(a) `Research/FlashOvernight2400/712/Domain.py`（`space()`）给出的父前缀行定义；(b) 大于 $2^{64}$ 素节点的 ECPP/Pocklington 素性库（`Research/GeminiMorning2400/Key7x12/Certs/PrimeBank7x12.json`、`Research/DualKeyBreakthrough2400/A/Next712/K712.py` 与本轮 `Certificates.json["pocklington_new"]`）；(c) `Certificates.json` 中的根集与所有者边表。
- **独立实现部分**：`Verify.py` 中的 `ExactState`、`validate_forest_shape`、`forest_lower_exact`、`is_prime64`、`verify_pocklington_bank`、`assert_abundancy_ban_exact` 完全独立于冻结代码库 `Research/DualKeyBreakthrough2400/A/Next712/Compose.py`（`C.State` / `C.Forest`）与 `Verify7x12.py` 编写。全部 `(7, 12)` 证书均由两套实现分别求值并断言**下界精确整数逐位相等**且严格 $> 10^{2400}$。

### 1.2 完整闭合父前缀 `42,10,96`（覆盖最后一格 `42,10,96 | 4` 的全部合法 $v_{Q_{115}}(N) \ge 1$）

由冻结 `Research/GeminiMorning2400/Key7x12/Residual4.json` 核对：父前缀 `42,10,96`（行 `[(7,12),(16148168401,42),(173,10),(3,96)]`，规范禁素 `(19,)`）的 29 位枢轴为
$$\text{piv}_{96} = 48845962828028421155731228333,$$
其余 5 格 `{2,6,8,10,12}` 已由 PR #24 `BatchSweep7x12.json` 闭合，**仅余唯一一格 `42,10,96 | 4`**。

**步骤 1（精确有理数丰度禁素与 115 位素数 $Q_{115}$ 的递归 Pocklington 确定性证明）。**
1. 在 `pk96 = cells["42,10,96"] + [(piv96, 4)]` 上，`assert_abundancy_ban_exact` 与 `V7.assert_abundancy_ban712` 均独立验证了 `absent = (5, 11, 13)`（由精确有理数交叉相乘 $I_{\min}\cdot\frac{b+1}{b} > 2$ 成立），故总禁素集为 $\text{bad} = (19, 5, 11, 13)$。
2. 令 $Q_{115} = \sigma(\text{piv}_{96}^4) = \Phi_5(\text{piv}_{96})$（115 位整数，$Q_{115} \equiv 1 \pmod 4$，$v_{Q_{115}}(D) = 1$）。因
   $$Q_{115} - 1 = \text{piv}_{96}(\text{piv}_{96} + 1)(\text{piv}_{96}^2 + 1),$$
   且 $\text{piv}_{96} + 1 = 2 \cdot 11 \cdot 29 \cdot 1873 \cdot 40876172057323775375641$，令 $F = \text{piv}_{96}(\text{piv}_{96}+1)$，则严格有 $F^2 > Q_{115}$。`Certificates.json["pocklington_new"]` 给出包含 $\text{piv}_{96}$、$40876172057323775375641$ 与 $Q_{115}$ 的完整递归 Pocklington 链（全部终结于 `<2^64` 12 基确定性 Miller–Rabin 素数），`Verify.py` 纯标准库离线复验通过。

**步骤 2（对 $v = v_{Q_{115}}(N) \ge 1$ 的完备互斥覆盖与严格无穷尾段）。**
1. **无穷尾段 $v \ge 3$（含一切合法奇偶指数 $v \in \{4, 5, 6, \dots\}$）**：
   构造不含 $Q_{115}$ 的辅助森林（`Certificates.json["parent_42_10_96_closure"]["aux_tail_v_ge_3"]`，5 根 / 2,411 边，全部节点素性确定性复验通过，且严格满足 $Q_{115} \notin V$）。在 `pk96` 上两套引擎独立算得
   $$L_{\text{aux}} = \text{forest\_lower\_exact} = \text{Compose.Forest} \approx 10^{2270}.$$
   令 $u_{\text{aux}} = L_{\text{aux}} / Q_{115}^{v_{Q_{115}}(D)} = L_{\text{aux}} / Q_{115} \ge 10^{2155}$。因 $Q_{115} \mid D \mid U_{\text{aux}}$，辅助森林计价的所有因子中除被除掉的 $Q_{115}^1$ 外均与 $Q_{115}$ 严格互素（零重复计价），故对任意 $v \ge 3$，均有
   $$N \ge u_{\text{aux}} \cdot Q_{115}^v \ge u_{\text{aux}} \cdot Q_{115}^3 > 10^{2500} > 10^{2400}.$$
   （作为冗余交叉核验，`Verify.py` 还单独验证了 $v=4$ 为禁素冲突、`v=5` 双引擎森林达 `floor = 2686 > 2400`。）
2. **显式分支 $v = 2$（非 Euler 偶次）**：
   证书 `v_2_even`（9 根 / 291 边，全部节点素性确定性复验通过）在 `pk96 + [(Q115, 2)]` 上两套引擎均给出 **`floor = 2408 > 2400`**。
3. **显式分支 $v = 1$（唯一 Euler 素数，`fixed_euler = True`）**：
   此时 $(Q_{115}+1)/2 = 3 \cdot C_{114} \mid N$ 且全森林失去 Euler 折扣（`fixed_euler = True`）。证书 `v_1_euler`（5 根 / 2,411 边，由仓库已认证 `42,10,96|h=2` 与 `Shared42x10h*`/`BatchSweep7x12` 边池合并而成，全部节点素性均由 `PrimeBank7x12` + `K712` + `is_prime64` 确定性复验通过）在 `pk96 + [(Q115, 1)]` 上两套引擎均给出 **`floor = 2462 > 2400`**。

综上所述，$v_{Q_{115}}(N) \in \{1, 2\} \cup \{v \ge 3\}$ 全域无遗漏排尽，条件格 `42,10,96 | 4` 闭合，**整个父前缀 `42,10,96` 完整闭合**！

### 1.3 完整闭合父前缀 `42,10,48`（排尽唯一剩余条件格 `42,10,48 | 16`）

由 `Residual4.json` 核对：父前缀 `42,10,48`（枢轴 `1050148826719336195721`）仅余唯一一格 `42,10,48 | 16`。
在 `pk48 = cells["42,10,48"] + [(1050148826719336195721, 16)]` 与 `absent = (5, 11, 13)`（精确有理数丰度复验通过）下，以 PR #24 `BatchSweep7x12` 中 `42,10,48|h=18` 森林为种子经根提升迁移并追加 34 条 `<2^64` 确定性素数瓶颈边，得到证书 `parent_42_10_48_closure`（8 根 / 458 边，全部节点素性确定性复验通过）。两套引擎均给出精确整数下界 **`floor = 2406 > 2400`**（0.12s 重放），**整个父前缀 `42,10,48` 完整闭合**！

---

## 2. 修正后的通用数学定理（针对 `Review.md` 全部审阅项）

### 2.1 修正版定理 C2.1：匿名合数块的平方自由统一排除与分层定理（`PROVED_GENERAL_LEMMA`）

**假设与精确定义。**
设 $N \le B$ 为奇完全数，$U \mid N$ 为未分解的合数块（$\operatorname{rad}(U)$ 未知），并设我们已有一个合法整数下界 $L \le N$ 满足以下**精确分解与互素条件**：
$$L = U \cdot L_{\perp}, \qquad L_{\perp} \le \frac{N}{\prod_{r \mid U} r^{v_r(N)}} \quad\text{（等价地，}L_{\perp}\text{ 的全部素因子计价均与 }U\text{ 严格互素）}.$$
（在所有者森林框架下，若 $U \mid D$，森林节点集 $V$ 满足 $\forall v \in V,\, v \nmid U$，且叶余因子均经 `nonsupport(S, U_all)` 剥离了 $D$，则森林下界 $L$ 恰好包含 $U^1$ 且其余全部因子与 $U$ 严格互素，严格满足上述假设，**零重复计价**。）

**定理 C2.1（修订版——平方自由与三素数/半素数精确排除定理）。**
设 $U \mid N$ 为**平方自由**正整数（即 $\mu^2(U)=1$，$\Omega(U) = \omega(U) \ge 1$ 任意），且 $L = U\cdot L_\perp \le N \le B$ 满足上述互素条件。记 $q$ 为 $N$ 的唯一 Euler 素数，令 $p_1 < p_2 < \dots < p_k$ 为 $N$ 的全部互异素因子。则：
1. **无 Euler 素数情形（$q \nmid U$）**：对每个素因子 $r \mid U$，必有 $v_r(N) \ge 2$，故 $U^2 \mid \prod_{r\mid U} r^{v_r(N)}$，从而
   $$L \cdot U = L_\perp U^2 \le N \le B.$$
   因此，只要 **$L \cdot U > B$**，一切不含 Euler 素数的平方自由分解（**不限 $\Omega(U)$ 大小！**）均无条件排除。
2. **含 Euler 素数一般情形（$q \mid U$，不区分 $q$ 的排位）**：对每个 $r \mid (U/q)$ 均有 $v_r(N) \ge 2$，故 $q(U/q)^2 = U\cdot(U/q) \mid \prod_{r\mid U} r^{v_r(N)}$，从而
   $$L \cdot \frac{U}{q} = L_\perp U \cdot \frac{U}{q} \le N \le B \implies \frac{U}{q} \le \frac{B}{L}.$$
   由 Acquaah–Konyagin (2012) 无条件界 $q \le p_k < (3N)^{1/3} \le (3B)^{1/3}$，两式相乘得 $U < (3B)^{1/3} B / L$，即 $(UL)^3 < 3B^4$。因此，只要精确整数不等式
   $$(U \cdot L)^3 > 3 \cdot B^4 \qquad (\text{对 } B=10^{2400}\text{ 即 } U\cdot L > 1.443\times 10^{3200})$$
   成立，**一切平方自由分解（无论 $q \mid U$ 与否、无论 $q$ 位于何处、无论 $\Omega(U)$ 多大）均被无条件整体排除！**
3. **精细排位界（半素数 $U = r_1 r_2$ 与三素数 $U = r_1 r_2 r_3$，$r_1 < r_2 < r_3$）**：
   - 当 $q = r_2$（半素数较大因子）或 $q = r_3$（三素数最大因子）：需 $(UL)^3 > 3B^4$；
   - 当 $q = r_1$（半素数较小因子）：非 Euler 补齐得 $r_2 \le B/L$；因 $r_1 < r_2 \le p_k$，故 $r_1 \le p_{k-1} < (2B)^{1/5}$（Zelinsky 2019）且 $r_1 < r_2 \le B/L$，得双重必要条件 $(UL)^5 < 2B^6$ 且 $U L^2 < B^2$；
   - 当 $q = r_2$（三素数中间因子）：非 Euler 补齐得 $r_1 r_3 \le B/L$；因 $r_2 < r_3 \le p_k$，故 $r_2 \le p_{k-1} < (2B)^{1/5}$（Zelinsky 2019），得 $(UL)^5 < 2B^6$；
   - 当 $q = r_1$（三素数最小因子）：非 Euler 补齐得 $r_2 r_3 \le B/L$；因 $r_1 < r_2 < r_3 \le p_k$，故 $r_1 \le p_{k-2} < (2B)^{1/6}$（Bibby–Vyncke–Zelinsky 2021），得 $(UL)^6 < 2B^7$。
   （注意对 $B = 10^{2400}$，$(2B^7)^{1/6} < (2B^6)^{1/5} < (3B^4)^{1/3}$，故 $(UL)^3 > 3B^4$ 自动蕴含所有排位情形！）
4. **含重素因子情形（$U = s\cdot k^2$，$s = \operatorname{sf}(U)$，$k > 1$）**：此时 $k^2$ 已包含在 $U$ 内，额外平方补齐仅提供 $s$（若 $q \nmid s$）或 $s/q$（若 $q \mid s$），不再由 $U$ 的总位阶保证，须结合 $k$ 的 Wieferich 平方条件（$r^2 \mid \Phi_d(T)$）与粗度 $R$ 单独处理（标记为 `PARTIAL`：非平方自由大块尚无与 $U$ 同量级的通用免分解下界）。

**对 `(11, 6)` $f=196$（$U = \Phi_{197}(45319)$，913 位）的严格重述**：
`Verify.py` 直接验证了 `all(U % q != 0 for q in V_all)`（严格互素），且 `no3` 分支 $L_{\text{no3}} \ge 10^{2193}$，故 $L_{\text{no3}} \cdot U > 10^{3105} \gg 10^{2400} = B$，由定理 C2.1(1) 无条件排除**一切不含 Euler 素数的平方自由分解（任意 $\Omega(U)$）**；含 Euler 素数情形距 $10^{3200}$ 阈值仍差 95 位（`OPEN`）。

### 2.2 修正版定理 C3.1：共享根提升的合法性、非减条件与不可比性（`PROVED_GENERAL_LEMMA`）

**定理 C3.1（修订版——根提升迁移定理）。**
设供体森林 $(R_0, E_0, h)$ 经根提升算子 $\mathcal{T}_{\text{prom}}$ 迁至目标状态 $S_i$ 得到 $(R_i, E_i, h)$，并设朴素删除算子 $\mathcal{T}_{\text{del}}$ 得到 $(R_i', E_i', h)$。记被提升节点集为 $P_{\text{prom}}$，其保留的后代集为 $D_{\text{prom}}$。则：
1. **结构合法性与零重复计价（无条件成立）**：$(R_i, E_i, h)$ 恒满足森林形状合法性（根整除 $D(S_i)$ 或在 `present` 中、所有者不整除 $D(S_i)$、单父无环、零重复计价）。
2. **非减充分条件**：若 $D_{\text{prom}} = \varnothing$（被提升节点均为叶节点），或 $D_{\text{prom}}$ 中无素数整除 $(R_i', E_i')$ 在任意节点取极小值时的叶余因子 `C_val`，且 Euler 槽位不因新增根而降低，则 $L_{\text{prom}}(S_i) \ge L_{\text{del}}(S_i)$（**非减，不一定严格大于**）。
3. **一般情形不可比性与逐例复验要求**：当 $D_{\text{prom}} \ne \varnothing$ 时，支持集屏蔽因子 $U$ 扩张了 $\prod_{w \in D_{\text{prom}}} w$，可能削减其他根的 `C_val`；若被提升根的极小路径未访问 $w$，则可能出现 $L_{\text{prom}}(S_i) < L_{\text{del}}(S_i)$。因此，任何跨键/跨前缀迁移的数值增益**绝不能由一般性定理推得，必须在每个目标前缀上独立重算精确整数下界**。

（原报告的 4 大多键分片具体数值增益已由 `Verify.py` 逐例确定性重放：`P19_I00000` +48..+49 位、`P19_I00001` +140..+154 位、`P13_I00001` +66 位、`P19_I00002` +113..+114 位。）

### 2.3 修正版定理 C1.2（共享证明 DAG）与定理 D.1（通用 Fermat–Lifting）
- **定理 C1.2**：保持 `PROVED_GENERAL_LEMMA`，补充明确：(1) `SPLIT` 节点的辅助森林必须显式剔除分裂素数 $r$ 并验证 $r \mid D(S_i) \mid U_{\text{aux}}$，尾段仅使用 $(L_{\text{aux}} / r^{v_r(D)}) \cdot r^k > B$；(2) `ABUND_BRANCH` 的禁素必须在每个目标前缀上独立交叉相乘验证；(3) 跨禁素收缩迁移必须逐格重算下界。
- **定理 D.1**：经审阅保持 `VERIFIED` / `PROVED_GENERAL_LEMMA`：对任意规范禁素 $b \in \text{bad}(p)$ 与任意 $f$ 满足 $b(b-1) \mid (f+1)$，对一切素数 $q \ne b$ 恒有 $b \mid \sigma(q^f)$，直接排除 `(31, 268)` 中 $\alpha \equiv 41 \pmod{84}$、$\alpha \equiv 109 \pmod{220}$ 与 $\alpha \equiv 341 \pmod{684}$ 等无穷族。

---

## 3. 并行目标进展与下一步关键分支

1. **`(7, 12)` `42,10,* | h=2`（11 格，共享素根 $r_2 = 11710283720525494576489$）**：
   - 本轮已通过纯 stdlib 递归 Pocklington 认证 $r_2$（23 位）与 $q_{34}$（34 位），并利用仓库已认证边池在 `42,10,10|2` 上直接闭合 $k=4$（`floor=2466`）与 $k=8$（`floor=2532`），结合此前 $k \ge 12$ 尾段闭合，仅余 $k \in \{2, 6, 10\}$（其中 $k=2$ 已达 `2344`，仅差 56 位；$k=10$ 已达 `2380`，仅差 20 位）与 `42,10,2|2`。**这是下一轮最快可一次再清 11 格的目标。**
2. **`(7, 12)` 其余近终点父前缀**：`42,10,60|6` & `42,2,60|6`（共享 24 位枢轴，各余 1 格）、`12,2,12|{2,4}`（余 2 格）。
3. **`(11, 6)` $f=196$ 与 $f=156, 136, 32$**：`f=196` `has3_no5` 分支因 $v_3=4 \to 11^2$ 瓶颈停在 `2039`，下一步应显式分裂 $v_3(N)$ 并结合全局 11-来源守恒；`f=156` 利用 $5\mid p_{156}+1$ 进一步收尾。
4. **`(31, 268)` `7/1/1`**：将 $\alpha=5 \Rightarrow q\equiv 1\pmod 7$ 与 $\alpha=9 \Rightarrow q\equiv 1\pmod{11}$ 同余筛接入定向 `1/8` 仿射盒验证。