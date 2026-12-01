# PerfectNumbers 2400 · 上一轮研究（`GeminiApp20261201`）逐项数学审阅报告（Review.md）

- **审阅对象**：`Research/GeminiApp20261201/OriginalProof.md`、`Research/GeminiApp20261201/OriginalVerify.py` 与 `Research/GeminiApp20261201/Review.md`
- **基线提交（`origin/main`）**：`92806a8c816ff167037ae42eab876f195b1ebd0e`
- **对照前沿包（PR #24）**：`Research/GeminiMorning2400/{Proof.md,Results.json,OpenFrontier.json,Verify.py}`
- **审阅原则**：严格区分一般性定理证明与有限数值检验；对每项结论明确标定 `VERIFIED`、`CORRECTED`、`PARTIAL` 或 `OPEN`，并给出修正路径或反例。

---

## 1. 审阅总表

| 编号 | 原报告条目 | 审阅结论 | 核心问题与处理方式 |
|---|---|---|---|
| **R-1** | 定理 C2.1（匿名合数块 $\Omega(U)=3$ 与半素数情形） | **`CORRECTED`** | 原证明在平方自由 $U=p_1p_2p_3$ 下误称“至少两个较小因子非 Euler”，遗漏了 Euler 素数位于 $p_1$ 或 $p_2$ 的情形，且未严格定义 $L$ 的支持集与无重复计价条件。已在修订版 `Proof.md` §2.1 中重写并严格分情形证明全部平方自由 $U$（含任意 $\Omega(U)$）及各 Euler 位置。 |
| **R-2** | 定理 C3.1（共享根提升“严格正向净增”） | **`CORRECTED`** | 原陈述声称根提升带来一般性“严格正向净增”不成立。已严格区分：(1) 结构合法性（恒成立）；(2) 仅当被提升节点为叶节点或保留子树与其余根叶余因子互素时保证**非减**（$L_{\text{prom}} \ge L_{\text{del}}$）；(3) 一般情形下扩展 $U$ 会削弱其他根的 `C_val`，可能出现 $L_{\text{prom}} < L_{\text{del}}$（不可比）。已改写定理并逐例复验数值增益。 |
| **R-3** | 定理 C1.2（共享证明 DAG 完备性） | **`CORRECTED`** | 原陈述对 `SPLIT` 辅助尾段和跨前缀 `ABUND_BRANCH` 适用条件表述略简。已在 `Proof.md` §2.3 中补充显式前提：(i) 辅助森林必须剥离分裂素数 $r$ 且 $r\mid U_{\text{aux}}$；(ii) 每次目标迁移必须独立重核禁素与 Euler 状态；(iii) 明确指出 `ExactState` 与 `Compose.Forest` 共享的底层输入，不误称完全独立。 |
| **R-4** | `(11,6)` $f=196$ 913 位块 $U=\Phi_{197}(45319)$ | **`VERIFIED`（经表述收紧）** | 粗度 $R=5\times 10^8$（134,146 素数 0 命中）、合数性（Fermat 基 2）、非平方性与 `no3` 下界 $L=10^{2193}$ 经 `Verify.py` 重放无误；且原脚本虽称“所有节点 $<5\times 10^8$”，实际 `Slim/F2` 含少量 $>5\times 10^8$ 节点，新版 `Verify.py` 改为直接断言 `all(U % q != 0 for q in V_all)` 严格验证互素性。同时按修订版定理 C2.1，在 `no3` 分支下 $L\cdot U > 10^{3105} \gg B$ 实际无条件排除**全部非 Euler 平方自由 $U$（任意 $\Omega(U)$）**，而非仅 $\Omega(U)=2$。 |
| **R-5** | 通用 Fermat–Lifting 指数排除定理（定理 D.1） | **`VERIFIED`** | 证明严格无误：对任意规范禁素 $b \in \text{bad}(p)$ 与任意素数 $q \mid N$，必有 $q \ne b$，故 $b(b-1)\mid (f+1)$ 必强制 $b\mid\sigma(q^f)$（$q\equiv 1\pmod b$ 时 $\sigma(q^f)\equiv f+1\equiv 0\pmod b$；$q\not\equiv 0,1\pmod b$ 时由 Fermat 小定理得 $q^{f+1}\equiv 1\pmod b$）。补充明确：原 `Verify.py` 中对 $q<400$ 的遍历仅为有限健全性检验，定理本身由上述纯代数证明确立。 |
| **R-6** | 外部文献定理引用（Acquaah–Konyagin 2012、Zelinsky 2019、Bibby–Vyncke–Zelinsky 2021、Ochem–Zelinsky 2026、Clayton–Hansen 2023） | **`VERIFIED`（加注边界）** | Acquaah–Konyagin ($p_k < (3N)^{1/3}$, 非 Euler $p_i < (2N)^{1/4}$)、Zelinsky ($p_{k-1}<(2N)^{1/5}$)、Bibby–Vyncke–Zelinsky ($p_{k-2}<(2N)^{1/6}$) 均对一般奇完全数无条件成立，完全支持定理 C2.1 的使用方式。明确加注：Ochem–Zelinsky (2026) Lemma 5 为一般初等乘法阶引理（不依赖 restrained 假设），而其主定理 $q \ge 2.3\times 10^{10}$ 仅适用于 restrained 奇完全数，本证明未引用后者。 |
| **R-7** | `(7,12)` `42,10,96\|4` 的 $v_Q \ge 2$ 排除（Rev 2） | **`CORRECTED`（尾段补强并升格为全父前缀闭合）** | 原 Rev 2 将 `st96_6.base > B` 用作 $v_Q \ge 6$ 尾段存在潜在瑕疵：`st96_6.base` 依赖 $\sigma_{\text{odd}}(Q^6)$ 与 `st.rows` 的互素性，未单独证明 $v \ge 6$ 单调覆盖。本轮改用**不含 $Q_{115}$ 的辅助森林**（`lb_aux_floor = 2270`，`aux_unit = lb_aux // Q115` 严格与 $Q_{115}$ 互素），直接证得对一切 $v \ge 3$ 均有 $\text{aux\_unit}\cdot Q_{115}^v \ge \text{aux\_unit}\cdot Q_{115}^3 > 10^{2500} > B$，并成功闭合最后的 $v_Q = 1$（`floor = 2462`），从而完整闭合整个父前缀 `42,10,96`！ |
| **R-8** | 报告与 `OriginalVerify.py` 的一致性检查 | **`CORRECTED`** | 原报告中提及 `42,10,*\|h=2` 在 10/11 父前缀闭合 $k\ge 12$，但 `OriginalVerify.py` 未嵌入该批复验；原脚本也未将 `Certificates.json` 独立分离。本轮将全部已声明闭合成果的证书独立存于 `Certificates.json`，并确保 `Proof.md` 中声明的每一项闭合均在 `Verify.py` 中实际执行并有耗时与输出摘要。 |

---

## 2. 重点缺陷深度剖析与修正说明

### 2.1 匿名合数块定理（R-1）的原错因与完整修复
1. **原错因**：原定理 C2.1 第 3 条对平方自由 $U = p_1 p_2 p_3$（$p_1 < p_2 < p_3$）写道“至少两个较小因子非 Euler，故 $p_1 p_2 \le B/L$”，这是**错误的**：若唯一 Euler 素数 $q = p_1$，则非 Euler 的是 $p_2, p_3$，只能推出 $p_2 p_3 \le B/L$ 而非 $p_1 p_2 \le B/L$（事实上 $p_1 p_2 < p_2 p_3 \le B/L$ 依然成立，但原论证对 $p_3$ 用了 $p_3 < (3B)^{1/3}$ 却把 $p_1 p_2$ 当作补齐因子，逻辑跳跃且混用了不同因子！）。
2. **严格修复（详见 `Proof.md` §2.1）**：
   - 先精确定义 $L$：设 $U \mid N$，下界 $L$ 形式为 $L = U \cdot L_{\perp}$，其中 $L_{\perp} \mid N$（或 $L_{\perp}$ 是 $N / \prod_{r\mid U} r^{v_r(N)}$ 的已证整数下界）满足 $\gcd(L_{\perp}, U) = 1$（对所有者森林而言，须显式验证森林全部节点 $V$ 均不整除 $U$ 且所有叶余因子均通过 `nonsupport(S, U_all)` 剥离了 $U$）。
   - **平方自由 $U$ 的统一结论（任意 $\Omega(U) \ge 1$）**：
     - 若 $U$ 不含 Euler 素数：所有 $r \mid U$ 均有 $v_r(N) \ge 2$，故 $U^2 \mid N$，因 $\gcd(L_\perp, U) = 1$ 立得 $L_\perp U^2 = L \cdot U \le N \le B$。**只需 $L \cdot U > B$ 即可无条件排除！**
     - 若唯一 Euler 素数 $q \mid U$：所有 $r \mid (U/q)$ 均有 $v_r(N) \ge 2$，故 $q (U/q)^2 = U \cdot (U/q) \mid N$，立得 $L_\perp U (U/q) = L \cdot (U/q) \le B \implies U/q \le B/L$。
       - 一般地（不区分 $q$ 的排位）：由 Acquaah–Konyagin (2012)，$q < (3B)^{1/3}$，故 $U = q(U/q) < (3B)^{1/3} B/L \iff (UL)^3 < 3B^4$。
       - 精细分位（$U = p_1 p_2 p_3, p_1 < p_2 < p_3$）：
         - $q = p_3$：$p_1 p_2 \le B/L$，$p_3 < (3B)^{1/3} \implies (UL)^3 < 3B^4$；
         - $q = p_2$：$p_1 p_3 \le B/L$，$p_2 \le p_{k-1} < (2B)^{1/5}$（Zelinsky 2019）$\implies (UL)^5 < 2B^6$（比 $3B^4$ 更强）；
         - $q = p_1$：$p_2 p_3 \le B/L$，$p_1 \le p_{k-2} < (2B)^{1/6}$（Bibby–Vyncke–Zelinsky 2021）$\implies (UL)^6 < 2B^7$（更强）。
       - 半素数 $U = p_1 p_2$（$p_1 < p_2$）：
         - $q \nmid U$：$L \cdot U \le B$；
         - $q = p_2$：$p_1 \le B/L, p_2 < (3B)^{1/3} \implies (UL)^3 < 3B^4$；
         - $q = p_1$：$p_2 \le B/L, p_1 \le p_{k-1} < (2B)^{1/5}$ 且 $p_1 < p_2 \le B/L \implies (UL)^5 < 2B^6$ 且 $U L^2 < B^2$。
   - **含重素因子情形（$U = s \cdot k^2$，$s = \operatorname{sf}(U)$，$k > 1$）**：此时 $U$ 本身已含 $k^2$，平方补齐仅额外贡献 $s$（非 Euler）或 $s/q$（$q\mid s$），不再由 $U$ 的总位阶控制，必须结合 $k$ 的 Wieferich 平方条件与 $R$-粗度分层处理，无法直接沿用 $(UL)^3 > 3B^4$。

### 2.2 根提升“严格增益”（R-2）的反例机制与定理改写
1. **结构合法性**：根提升算子 $\mathcal{T}_{\text{prom}}$ 仅删边、删点并将满足 $q\mid D(S_i)$ 的内部节点 $q$ 提升为根，绝不引入新有向边，故无环性、单父性与零重复计价恒成立。
2. **为何一般不保证“严格增益”甚至不保证“非减”**：
   - 设被提升节点 $q$ 保留的后代集合为 $D_q$。在 `forest_lower_exact` 中，支持集屏蔽因子为 $U = X \cdot D \cdot \prod_{\text{owners}} v \cdot \prod_{\text{roots}} r$。
   - 相对朴素删除 $\mathcal{T}_{\text{del}}$（删除 $q$ 及 $D_q$），根提升在 $U$ 中新增了 $\prod_{w \in D_q} w$。若存在其他根 $r' \ne q$ 的瓶颈余因子 `C_val = nonsupport(S, U)` 被某个 $w \in D_q$ 整除，而 $q$ 自身取最小值的指数 $f$ 并不触发子节点 $w$，则 $r'$ 损失了因子 $w^a$ 的计价而 $q$ 未补偿，导致 **$L_{\text{prom}} < L_{\text{del}}$（不可比）**！
   - 即使 $D_q = \varnothing$（$q$ 为叶节点，$U$ 不变），若 $q$ 具备 Euler 资格、$v_q(D)=1$ 且 $(q+1)/2 \mid U$，则 `node(q, 1, 1) = q`，可能出现 $L_{\text{prom}} = L_{\text{del}}$（零增益，仅非减）。
3. **正确改写**：仅在 $D_q = \varnothing$（或 $D_q$ 与其他根瓶颈余因子互素）时可证**非减** $L_{\text{prom}} \ge L_{\text{del}}$；一切实际迁移增益均须在每个目标前缀上独立运行精确整数 DP 逐例复验。