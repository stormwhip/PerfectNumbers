# 原始文献核验：除子格、赋值与奇完全数的比较界

**结果。** 核对 CHGN 作者 [ePrint 原稿](https://eprint.iacr.org/2004/339.ps)及四组作者／期刊 PDF 的原始陈述。以下写明可进入证明的前提和两个可复算的反例；这不是对历史全树或 72 小时条件的重放，不新增闭键或闭片。设 $N\le10^{2400}$ 为假设的奇完全数，$N=q^\alpha m^2$ 为 Euler 分解，$q\equiv\alpha\equiv1\pmod4$。

## 1. CHGN：渐近定理不代替有限窗口的证书

[Coppersmith–Howgrave-Graham–Nagaraj, *Divisors in residue classes, constructively*, Math. Comp. 77 (2008), 531–545](https://doi.org/10.1090/S0025-5718-07-02007-8)。原稿摘要：$0\le r<s<C$、$(r,s)=1$、$s\ge C^\lambda$、固定 $\lambda>1/4$，可构造全部落在 $r\bmod s$ 的除子，且解数 $O((\lambda-1/4)^{-3/2})$。**指数是解数界，不是这组实例的运行时间。** 原稿 Cor. 2.1 的主项不等式，在 $s=C^\lambda,C^\delta<|x|<C^\gamma$ 的记号下，是 $\gamma h(h-1)-2u(\lambda+\delta)h+u(u+1)<0$，$h>u>0$。不把渐近不等式直接当有限整数输入的验收。1/4 端点可另参 [Cohn–Heninger, Thm. 1.1](https://arxiv.org/html/1008.1284v1#S1.Thmtheorem1) 的一元首一未知因子定理；不能称它是 CHGN 的端点或承诺在当前实例可低成本重放。旧 1/3 比较来自 [Lenstra](https://doi.org/10.1090/S0025-5718-1984-0726007-1)，严格条件 $s^3>C$。

- 对单位类，先从 $C$ **反复**除去与 $s$ 的 gcd 直至互素，真除子不受影响；不能只除一次。若 $(r,s)>1$，不能将该类直接传给单位类定理。可设 $g=(r,s)$；$g\nmid C$ 则空，否则代入 $d=g d'$, $d'\mid C/g$, $d'\equiv r/g\pmod{s/g}$。约化后的类为单位类，再按上法清理；原窗口的界亦须随缩放。$s\ge C$ 先处理至多一个正代表的平凡情形。
- 有限证书：窗口 $|w|\le W$、真解 $d=s(x_0+w)+r\ge D_0$，$f=w+x_0+(r s^{-1}\bmod C)$。基为 $C^{u-k}f^k$（$0\le k\le u$）及 $w^{j-u}f^u$（$u<j<h$），每项真解处被 $d^u$ 整除。验证 $H=\sum a_jw^j$ 是基的**非零整数行组合**且 $\sum |a_j|W^j<D_0^u$；得 $H(w)=0$（整数零，不只是模零）。然后精确验证全部整数根并逐个回代实际除法；最后核对各窗口的完整覆盖。随机／浮点规约可作发现但不在可信基中；规约失败、根枚举超限或漏窗均为未决，不得判空。见[旧窗口推导](../UnifiedEvening2400/E/DivisorWindow.md#L3-L9)。
- 具体内位：$(31,268)$ 唯一首纤维 $3229^{102}\parallel N$，两个母块 $A=\Phi_{269}(31)/3229$、$C=\Phi_{103}(3229)$。下限矩形 $i=v_{31}(q+1)\ge a,j=v_{3229}(q+1)\ge b$ 只给 $q\equiv-1\pmod{31^a3229^b}$；另给 $q\equiv1\pmod{4\ell}$（母指标 $\ell=269$ 或 103，指标例外已单查）。**不可**添加只对精确赋值成立的奇乘数筛来覆盖整个矩形。报告明确是空的除子表、仅排除可证合数的表，还是仍保留未经认证的除子。前沿比较见[历史 1/3 前缀表](../LiteratureBreakthrough2400/DivisorClasses.md#L3-L13)。

## 2. Nielsen：本原份额与指标份额分开付费

[Nielsen, *Odd perfect numbers, Diophantine equations, and upper bounds*, Math. Comp. 84 (2015), 2549–2567，作者 PDF](https://mathdept.byu.edu/~pace/BestBound_web.pdf)（[DOI](https://doi.org/10.1090/S0025-5718-2015-02941-X)）。引理 3.3：奇素目标 $t<10^4$、奇素来源 $r$、$n\ge1$，若 $r^{t-1}\equiv1\pmod{t^n}$，则 $r\ge\min(t^{n-2},10^{1000})$，例外 $(r,t)=(40663372766570611389846294355914421,7)$，其阶为 6。**引理无 $\omega\le9$ 限制**；文中处理九素支的讨论不应读成引理的前提。但该文定理 2.6 排除两个来源共用大素因子的结论有 $\omega\le9$ 等条件；不能用于一般开放域。定理 3.8 给 $\omega(N)\ge10$。

对来源 $r^h\parallel N$ 与不同的靶 $t$，令 $k=h+1,d=\operatorname{ord}_t(r)$。准确赋值为

$$v_t(\sigma(r^h))=\begin{cases}0&d\nmid k,\\v_t(k)&d=1,\\v_t(r^{t-1}-1)+v_t(k)&1<d\mid k.\end{cases}$$

若 $r=t$，赋值恒为零。只能对第三种的本原份额用 Nielsen；普通 $h$ 偶，例外阶 6 不贡献。普通行有 $r^h\sigma(r^h)\mid N$（输出为奇、且与输入互素）和 $r^{2h}<N$，故 $r<10^{600}$，可去掉引理的 $10^{1000}$ 截断。Euler 行只有 $q^\alpha\sigma(q^\alpha)/2\mid N$；$\alpha\ge5$ 时仅裸幂就保证截断安全，$\alpha=1$ 若照用必须另给底的上界（例如 [Acquaah–Konyagin](https://doi.org/10.1142/S1793042112500935) 最大素因子立方界，或先前已证明的真正窗口）。每靶给同一 $r$ 的独立下界**取最大，不相乘**。精确固定行输出与 Euler 行的精确流量须先从各容量减掉，不把固定底已付输入与相同素底的输出需求整段相乘。

**两条回归测试（不是 OPN 存在性见证）。**

1. $r=127,h=6,(t_1,t_2)=(7,43)$：$\operatorname{ord}_7(r)=1,\operatorname{ord}_{43}(r)=7$，$\sigma(r^6)\bmod49=7$、$\sigma(r^6)\bmod43=0$。若 $L$ 是该行本原阶的 lcm，正确的是 $L\prod_t t^{v_t(k)-v_t(L)}\mid k$，不是 $L\prod_t t^{v_t(k)}\mid k$；这里错误式将断言 $49\mid7$。新联合价必须把 $v_t(L)$ 的指标份额与 $L$ 的指数预算一起付，不能再次收费；历史 $31,3229$ 普通奇阶集合恰满足互素条件。
2. 真素 $q=6671113$（试除至 2582）、$\alpha=5$ 给 $(v_{31}(q+1),v_{3229}(q+1))=(0,1)$；$\operatorname{ord}_{31}(q)=6$，$\sigma(q^5)\bmod31^2=651=21\cdot31$。$q,\sigma(q^5)$ 皆避开禁素 $7,11,19$。因此正轴之外的零坐标**不能**按零输出流计价。零地理坐标和零真实返流不是同一事件。见[历史修复](../Conserved2400/D/AxisProof.md#L1-L11)。

## 3. Ochem–Rao、Clayton–Hansen：可以安全叠进状态的计数与支撑条件

|原始出处|原始结论及适用边界|
|---|---|
|[Ochem–Rao, Math. Comp. 81 (2012) 1869–1877，作者 PDF](https://www.lirmm.fr/~ochem/opn/opn.pdf)|Thm. 1 $N>10^{1500}$；Thm. 2 $\Omega(N)\ge101$；Thm. 3 是**某个精确素幂成分** $p^{v_p(N)}>10^{62}$，不是 $p>10^{62}$，也不要求多个独立成分分别见证这些下界。作者[后续网页](https://www.lirmm.fr/~ochem/opn/)报 $10^{2200}$；标名 t2300 的合数表是面向目标的搜索台账，不是完成证明，更绝不是 2400 证书。|
|[Ochem–Rao, Math. Comp. 83 (2014) 2435–2439，作者 PDF](https://www.lirmm.fr/~ochem/opn/opnf.pdf)|Thms. 1–2：$7\Omega\ge18\omega-31$ 及 $\Omega\ge2\omega+51$。与其他重数下界取最大。|
|[Clayton–Hansen, Integers 23 (2023), A79，刊本](https://math.colgate.edu/~integers/x79/x79.pdf)|Thm. 1.3：$37\Omega\ge99\omega-187$；Thm. 1.4 要求 **$3\nmid N$** 才有 $19\Omega\ge51\omega-46$。只知当前尚未付出 3 或规范根并非 3 都不等于禁 3。Def. 2.12、Lemma 3.10：在实际平方普通来源 $p\ne3$ 中，限 $\Omega(\Phi_3(p))\in\{1,2\}$ 的子集有不同的链接靶。默认取最大输出；若 $p\equiv2\pmod3$ 且属两重数类、最大靶也被 $p'\equiv1\pmod3$ 的两重数类源发射，则改取较小靶。可以对已认证来源子集检验匹配或 Hall 必要条件，**不能**把所有实际边要求互异、默认各最大靶不重叠、把未知合数默认为一／两因子，或在未证真实指数 2 时声称原文直接适用。例：$\sigma(7^2)=3\cdot19$ 与 $\sigma(11^2)=7\cdot19$ 共享最大靶。|
|[Ochem–Zelinsky, arXiv:2607.19746v1](https://arxiv.org/abs/2607.19746)|Thm. 1 的 **restrained** 定义是恰一个偶指数 $\ge4$；那一行底为 3，指数至少 $23\,000\,000\,000$。不能用于已有两个普通高行的首纤维来强迫第三行；可独立使用其中初等阶条件。|

**状态账本。** 固定精确成分 $X$、剩余新底 $j$ 个且均 $\ge L$ 时，设 $F(\omega)$ 是适用的重数下界的整数上整最大值，则新增指数下界是 $\max(0,F(\omega(X)+j)-\Omega(X),2j-\delta)$，$\delta=1$ 仅在 Euler 可处于新底时，否则 0。几个下界作用于相同新成分，不能相加。匿名余块若仅知整除而未分解，不能将其当成精确分支或在与新底的支撑未知时另乘一遍。Ochem–Rao §3 的标准分支中，$d+1\mid h+1$ 可继承 $\sigma(r^d)\mid\sigma(r^h)$，故代表输出已含禁素确能排除整个倍数类；但代表行的精确赋值只能作下界，$I(r^d)$ 不能当上界，且依赖真实指数等于 $d$ 的矛盾不能外推。粗块只用确证的粗度与大小计支持数并上估丰度；不能默认平方自由、素性或与别块互素。

## 4. Zelinsky：最小素因子与实际 Euler 身份

[Zelinsky, *The sum of the reciprocals of the prime divisors of an odd perfect or odd primitive non-deficient number*, Integers 25 (2025), A59，刊本](https://math.colgate.edu/~integers/z59/z59.pdf)。正文命题 5 是 $H(N)\le 2+9/(4p_1^2)$，$H=\prod_{p\mid N}p/(p-1)$，$p_1$ 是**真实最小**素因子。若已证 $L\le p_1$，可以 $L$ 放右端来放宽；规范根、未证的“当前最小”不行。对已认证去重的强迫素支撑 $R$，用纯整数严格比较 $4L^2\prod_{p\in R}p>(8L^2+9)\prod_{p\in R}(p-1)$。若精确指数已知，另可用 $H(N)/2=\prod_{p^e\parallel N}(1-p^{-e-1})^{-1}$ 取任一已付子积（右端 $1+9/(8L^2)$），不与前式的同一支撑收费相乘。推论 1 的倒数和上界 $T(N)<\log2-11/(50p_1^2)$ 需要 $p_1\ge11$，且它的方向与 $H$ 相反，**不能**在右端换用下界 $L$。命题 3 是原始非亏情形下的倒数和下界，不能交换两个方向。

刊本命题 9 是无额外尺寸、指数或最小素数条件的 **Euler 候选**禁类：$q\equiv-1\pmod{165}$ 不可能是奇完全数的特殊素数。原文末尾把奇完全数记为 `q` 是排版笔误；证明清楚是 $N$。因 $q+1\mid\sigma(q^\alpha)\mid2N$，得 $165\mid N$，而引理 11 给 $5\parallel N$，与 $q\ne5$ 且唯一奇指数位已经是 $q$ 冲突。既不排普通源的此类素数，也不推出 $165\nmid N$。若本叶已禁 $3,5,11$ 中任一个，$q+1\mid2N$ 本身便已排去这一类；例如 $(31,268):f102$ 已禁 11，因此命题 9 不能在该域单独产生新增胜项。另外，[Zelinsky, A13 (2023)](https://math.colgate.edu/~integers/x13/x13.pdf) 命题 9、19 的 $p_2,p_4$ 是真实排序素数；Lemma 18 里的三成分是**真实最小三底**的精确成分，不能换成任选三条已固定行。

## 5. 比较必须跟随最新精确域，而非历史摘要

- $(31,268):f102$ 的 1/12、1/10、1/9 三档高次双正余数只是历史；[Dec02 1/8 基线](../Dec02Frontier2400/Reserve8Proof.md#L1-L19) 已重放 126,454 窗，剩三个 $\alpha=5$ 坐标与一个 $\alpha=9$ 坐标；该文排最后九次位，[五次证明](../Dec02Frontier2400/Reserve8FiveProof.md#L3-L11) 排三个五次位。因此当前**双正（按 $q+1$）高次余域已空**；一次 Euler 网格、单轴、原点不是同一集合。Dec02 [线性和指数总览](../Dec02Frontier2400/Readme.md#L21-L23) 的截断 $q<13\cdot10^{580}$、线性双正余 23,881，不能拿旧 24,346 作最新基线。
- 同一总览的五次原点 `q≤10^7` blanket 句不能直接继承：[旧近程核](../Dec02Frontier2400/VerifyOrigin05Small.py#L30-L36) 的 `range(1009,10**7,84)` 仅覆盖一个模 3 类；禁止 7 与 Euler 模 4 只强迫步长 28，不强迫丢弃另一模 3 类。后续 [V22 分域回执](../ProofTreeV22/ResidualEuler.md#L26-L48) 明确只收四个近程补充见证和另外三个互斥窄窗（4,677/5,860 对已排，1,183 保留），不把近程漏类或其它窗口报作已证。任何新账本应同时固定 $q+1$ 坐标与实际返流类，或明确把后者穷尽后才投影。
- 目前优先可做由命题 5 验证的纯整数支撑筛、命题 9 的确切 Euler 同余筛、以及 CHGN 有全根证书的短窗。三个步骤各自只能剔除有完整前提的精确局部；此审阅不把文献下界、启发式失败或成本估计记作新的排除对应量。
