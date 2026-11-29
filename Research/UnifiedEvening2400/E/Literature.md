# E　把文献定理变成可重放的分支条件

**范围。** 假设 $N$ 奇、$\sigma(N)=2N$、$N\le10^{2400}$。本轮在[冻结账本](../../AstraFinalAfternoon2400/OpenFrontier.json)的全部 50 根上区分了两种对象：完整的 $S=(p^{e+1}-1)/(p-1)$ 与除去已知因子的余块。39 个 $S$ 严格为合数且至少含两个不同素数，其余 11 个严格为素数；这不推出余块平方自由。复验了小指数因子图的全部双向 $\Phi_3$ 对，并把指数覆盖定理转成 14 行的条件约束。以下均为**已有理论的应用**，不是新发现普适排除定理；没有排除整个精确键，不新增闭片。不把这些结构约束重复登记为历史账本的条件证明。

## 1　完整根输出的精确分类

[Bennett–Levin，*The Nagell-Ljunggren equation via Runge's method*，Prop. 1、Thm. 2](https://arxiv.org/html/1312.4037v1#Thmtheorem1)：设整数 $|x|,|y|>1,n>2,q\ge2$，且 $(x^n-1)/(x-1)=y^q$。除原文列出的值 $3,5\mapsto11^2$、$7,4\mapsto20^2$、$18,3\mapsto7^3$、$-19,3\mapsto7^3$（左侧记 $x,n$，右侧是幂值）外，$q$ 为奇数、$n$ 的最小素因子至少 5、$|x|\ge10^4$ 且 $x$ 有素因子 $1\bmod q$。定理 2 还给出 $\Omega(n)\le3$，其中重数计入。作者没有证明一般方程仅有已知解。

**迁移。** 所有 50 个 $(p,e)$ 的 $p<10^4$、$e+1>2$ 且不是例外，因此**整个** $S$ 非完全幂。再以真因子或 Fermat 反证确证 $S$ 合数，即有 $\omega(S)\ge2$，因 $S$ 为奇数，所有这些因子都整除 $N$。无需分解 $S$。对 $\Phi_{103}(3229)$ 同理，因为指标是素数，圆分块就是完整 repunit；但在 $\Phi_{269}(31)/3229$、$\Phi_{277}(19)/(1109\cdot1176672733)$ 等**商**上不成立。实际的带平方因子反例为 $\sigma(557^2)=7^2\cdot6343$，剥离 $6343$ 就是平方。

[全键复验](CheckFrontier.py)：9 个由复合长度给真因子，10 个由试除给真因子，20 个给 Fermat 合数见证；6 个完全试除证素，5 个 Pocklington 证素（证全 $S-1$ 的因子及模幂/公因数，辅助素数确定性复验）。按根分解如下；每行的合数集是[账本](../../AstraFinalAfternoon2400/OpenFrontier.json)中该根键集减第三列。

|根|严格合数 $S$ 个数|严格素数 $S$ 的全部指数|
|---:|---:|---|
|19|15|18、30、46|
|7|12|4、12|
|11|3|16、18|
|31|4|无|
|13|4|4、6|
|3|1|6、12|

## 2　双向 $\Phi_3$ 边：完整的有限例外表

[Bibby–Vyncke–Zelinsky，*On the Third Largest Prime Divisor of an Odd Perfect Number*，Integers 21 (2021), A115，Thm. 2、Lemmas 4–5](https://arxiv.org/html/1908.09420v3#Thmtheorem5)。若 $a,b$ 为正整数，则 $a\mid b^2+b+1$ 且 $b\mid a^2+a+1$ 等价于 $5ab=a^2+b^2+a+b+1$。无序解为 $t_1=t_2=1$ 开始的相邻对，$t_{i+2}=(t_{i+1}^2+t_{i+1}+1)/t_i$。Vieta 换根得等价整数线性递推 $t_{i+2}=5t_{i+1}-t_i-1$。对 $k$ 个不同素因子按递增编号，作者 Thm. 2 是 $p_{k-i}^{2i+2}<2N$（$0\le i\le k-1$）。因而任意不同素因子 $a<b$ 的较小者满足 $a^4<2N$，不必猜 $a,b$ 为最大两素数。

[本界独立枚举](VerifyPairs.py)至 $a^4\ge2\cdot10^{2400}$ 即止，其后序列严格递增。884 个有序相邻对中，2 个含单位，729 个有短真因子，150 个有严格 Fermat 违例，余下 3 对全部通过至整数平方根的完整试除；没有把 Fermat 通过当作素数。原作者有更远的搜索报告，本轮不依赖其计算。三对为

|无序素对|若两底均 $3\mid v_p(N)+1$，额外强制条件|
|---|---|
|3、13|$3^2,13\mid N$，且 $61\mid\Phi_3(13)$，故 $61\mid N$|
|13、61|$\Phi_3(13)=3\cdot61,\ \Phi_3(61)=3\cdot13\cdot97$，故 $3^2\cdot97\mid N$|
|22419767768701、107419560853453|记底为 $P,Q$，$\gcd(\Phi_3(P)/Q,\Phi_3(Q)/P)=21$，故 $3^2 7^2\mid N$|

这里说的边是具体 $\Phi_3$ 输出；指数不必恰 2，只要长度为 3 的倍数。各整除随源的指数长度传递，两个不同精确成分的 $\sigma$ 可累加赋值。对于 50 根中的 8 个激活键：根 19 的 $e=2,8,14,20,32$ 及根 31 的 $e=2$ 不会以该根为端点有双 $\Phi_3$ 边；根 13 的 $e=2,8$ 只可能与 3 或 61 互馈；但规范根 13 已禁 31、11、7、19，不自动禁 3、61。其他 42 键仅可在下游应用。**不是**所有有向圈都可排除；若另一方向使用 $\Phi_5$ 等他项，上表无关。Lemma 4 的不同断言：正奇数 $p,q$ 满足 $q\mid p^2+p+1,p\mid q+1$ 则 $(p,q)=(1,1),(1,3)$；故一次 Euler 的 $q+1$ 不能和 $\Phi_3$ 互馈。

## 3　低偶指数覆盖与全局槽位

* [Ochem–Zelinsky，*On odd perfect numbers with exactly one even exponent greater than 2*，arXiv:2607.19746v1 (2026)，Thm. 1、Lemmas 3–5](https://arxiv.org/html/2607.19746v1)：若**恰一个**非 Euler 成分的偶指数 $h\ge4$、其余偶指数均为 2，则该成分底数为 3，$h\ge23,000,000,000$。这是预印本定理，不声称篇中计算在本项目独立重放。全为 2 的情形由 Steuerwald (1937) 排除（亦从 McDaniel 更强的指数模三定理得到）。故在本界下至少两处不同非 Euler 成分指数 $\ge4$，并不保证两者都 $\ge6$。碰到平方源 $s$ 时，若 $s,r$ 素、$t>1$，则 $s^2+s+1\ne r^t$（L3；也直接见 §1），单目标源不能在平方成分上无限复用。
* [Iannucci–Sorli，*On the total number of prime factors of an odd perfect number*，Math. Comp. 72 (2003), 2077–2084，原始摘要](https://www.ams.org/journals/mcom/2003-72-244/S0025-5718-03-01522-9/S0025-5718-03-01522-9.pdf)，另对照 [Evans–Pearlman，Fibonacci Quart. 45 (2007), 122–127，式 (1.4)](https://www.fq.math.ca/Papers1/45-2/quartevans02_2007.pdf)：若 $3\mid N$，则必有非 Euler 底 $t$，$\gcd(v_t(N)+1,15)=1$。理由是原定理排除了**每个**非 Euler 长度分别被 3 或 5 整除，不要求所有长度被同一个素数整除。长度至少 3 且是奇数，故该 $v_t(N)\ge6$。全 50 根有 14 行自身不能充当 $t$：19 的 2,4,8,14,20,32；7 的 4,24,34；11 的 4；31 的 2；13 的 2,4,8。其含三分支必需根外的高偶底。不要另与上一条**重复**支付；该 $t$ 可能已经登记、甚至就是 3。Evans–Pearlman 本文定理 1 另给：$7\mid N$ 时不可所有普通长度被 5 整除；定理 2：不可所有普通长度被 65 整除。式 (1.5),(1.7)–(1.9) 在该文明确**未给出证明**，故未入规则。
* [Clayton–Hansen，Integers 23 (2023), A79，Thms. 1.3、1.4 及 Lemma 3.10](https://arxiv.org/html/2303.11974v1#S3.E10)：$37\Omega\ge99\omega-187$；仅当 $3\nmid N$ 时可再用 $19\Omega\ge51\omega-46$。更有用的是局部单射：$S$ 仅含除 3 及 Euler 以外的精确指数 2 底；$S_i$ 要求 $\Omega(\Phi_3(p))=i$（含重数）。$S_1\cup S_2$ 有从源到输出素数的单射。默认选最大输出，但若底属于 $S_{2,2}$（$p\equiv2\bmod3$）且最大输出也由 $S_{2,1}$ 的源贡献，则选较小输出。故任意已证属于 $S_1\cup S_2$ 的源子集 $U$，可要求 $|\bigcup_{u\in U}\operatorname{supp}\Phi_3(u)|\ge |U|$，无需决定全局规则的分支。不可把规则用于未确证仅一个/两个带重数因子的合数；亦不可要求每个实际边都用不同目标。以上只提供必要条件，不能把未入已知表的素数删除。

## 4　匿名圆分与顺序约束的出处

[Nielsen，Math. Comp. 76 (2007), 2109–2126，§3 Lemmas 1–4、§4 Lemma 5](https://arxiv.org/html/math/0602485v1#S3)：

1. 奇素目标 $r\ne p$、$d=\operatorname{ord}_r(p)$。若 $d=1$，则 $v_r(\sigma(p^h))=v_r(h+1)$；若 $d>1$ 且 $d\mid h+1$，则是 $v_r(p^d-1)+v_r(h+1)$；否则为 0。若 $p=r$ 也是 0。Ochem–Zelinsky L5 的跨目标推论对三个不同素数 $x,s,p$ 要求 **$x,s\nmid p-1$**（指两者均不整除），且 $\operatorname{ord}_s(p)\mid\operatorname{ord}_x(p)$；这时任意 $h\ge1$，若 $x\mid\sigma(p^h)$ 必有 $s\mid\sigma(p^h)$。阶为 1 不能直接照搬：$p=11,x=7,s=5,h=2$ 时 $\operatorname{ord}_5(11)=1\mid\operatorname{ord}_7(11)=3$，但 $7\mid133$、$5\nmid133$。
2. Bang 原始素数引理在 $x\ge2$，$m>1$ 的例外为 $(x,m)=(2,6)$ 或 $m=2$ 且 $x+1$ 是二幂。对本项目奇底，偶长度只属 Euler，底 $1\bmod4$，例外消失。每个 $d>1$ 整除精确长度 $h+1$ 时都有一个阶恰 $d$ 的素子；同一底的这些子随 $d$ 不同而异，给出至少 $\tau(h+1)-1$ 个不同素因子。对于不同底，不能据此宣称子也不同；例如 $13\mid\Phi_3(3),\Phi_3(61)$。若 $r\mid d$，不能声明 $\operatorname{ord}_r(p)=d$，如 $3\mid\Phi_3(7)$ 但阶为 1。
3. Nielsen 此文的计数结果是 $\omega(N)\ge9$、$3\nmid N\Rightarrow\omega(N)\ge12$。后文 [Nielsen，Math. Comp. 84 (2015), 2549–2567](https://doi.org/10.1090/S0025-5718-2015-02941-X) 的无条件结论是至少 **10**，非 10 个新素。若有匿名块，已知支撑数和其中潜在支撑数都须纳入池中，不能把 10 个素数放在现有乘积以外。

## 5　历史强度与本界差距

[Ochem–Rao 作者原稿，§§3–5](https://www.lirmm.fr/~ochem/opn/opn.pdf)及[期刊](https://doi.org/10.1090/S0025-5718-2012-02563-4)分别证明 $N>10^{1500}$、$\Omega(N)\ge101$、有一个素幂成分 $p^h>10^{62}$；最后一个**不是**最大素数大于 $10^{62}$。[作者计算页](https://www.lirmm.fr/~ochem/opn/)另行报告 $N>10^{2200}$、$\Omega\ge121$，并把 $10^{2300}$ 标成目标表，本轮未重放该计算。阶段性禁根与酉因子丰度条件在[历史对照](../../LiteratureBreakthrough2400/Historical.md)已有审计。将历史 $10^{1500}$ 或报告的 $10^{2200}$ 与局部尺寸下界直接相乘没有依据。所有本页结论都不能将当前的 3031/3072 改成完整证明。

### 复验入口

从仓库根目录运行（仅标准库，明确拒绝 `-O`）：

```text
python Research/UnifiedEvening2400/E/CheckFrontier.py
python Research/UnifiedEvening2400/E/VerifyPairs.py
```
