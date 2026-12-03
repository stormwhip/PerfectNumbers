# 一般奇完全数的联合对偶界与奇赋值核

2026-12-03。理论整理依据 Gemini 修订稿 *Independent Frontier Theoretical Research on Odd Perfect Number Lower Bounds*，前序材料为 Claude 的独立研究报告。本文给出经审阅的公式、使用前提和精确算术复算入口。真实开放状态的对偶增益仍待测试，分片覆盖以[主线账本](CurrentStatus2400.md)为准。

设 \(\sigma(N)=2N\)、\(N\le M=10^{2400}\)，并写 \(N=q^\alpha\prod_s s^{e_s}\)，其中 \(q\equiv\alpha\equiv1\pmod4\)，其余 \(e_s\) 为正偶数。

## 任意偶指数的联合对偶界

设 \(U\) 是待计价的未知非 Euler 成分集合，\(K\) 是已另行计价的素数集合，\(F\) 是已证禁素集合。固定不同的奇目标素数 \(\ell_j\)。对成分 \(s^{2b}\)，写
\[
a(s,b)=\log\frac{\sigma(s^{2b})}{s^{2b}},\qquad v_j(s,b)=v_{\ell_j}(\sigma(s^{2b})).
\]
分支须保证 \(U\) 的总供给满足 \(\sum_U a\ge A\) 和 \(\sum_U v_j\ge d_j\)。其余成分的供给应以已知值或经证实的上界从需求中扣除。令 \(c_j\) 为对应的逐成分赋值上限，可从 \(v_{\ell_j}(N)\) 的分支上限取得。对数均为自然对数。

取 \(B\ge5\)、\(0\le\lambda<1\)、\(\gamma,\mu_j\ge0\)，置 \(y_j=\lambda\log\ell_j+\mu_j\)。定义
\[
E(s,b)=\gamma a(s,b)+\sum_j y_jv_j(s,b)-2b\log s.
\]
因为目标素数幂的乘积整除 \(\sigma(s^{2b})\)，
\[
E(s,b)\le(\gamma+\lambda)\log\frac{s}{s-1}+
\sum_j\mu_jv_j(s,b)-2b(1-\lambda)\log s.
\]
若 \(3\) 为目标，记其乘子为 \(\mu_3\)，否则置 \(\mu_3=0\)。当 \(s\equiv1\pmod3\)，LTE 给出 \(v_3(\sigma(s^{2b}))=v_3(2b+1)\le b\)。其余 \(s\) 的该赋值为零。于是以下单个条件足以保证 \(s>B\) 时所有正偶指数的 \(E(s,b)\le0\)。
\[
(\gamma+\lambda)\log\frac B{B-1}+\mu_3+
\sum_{\ell_j\ne3}\mu_j c_j\le2(1-\lambda)\log B.
\]
确实，令 \(T=(1-\lambda)\log B\)。条件给出 \(\mu_3\le2T\)，所以 \(\mu_3v_3-2b(1-\lambda)\log s\le(\mu_3-2T)b\le\mu_3-2T\)，其余各项由条件左端其余各项控制。这里的 \(1\) 来自 \(v_3\le b\) 与尺寸成本的联合估计，实际赋值仍可大于 \(1\)。

对每个奇素数 \(s\le B\) 且 \(s\notin K\cup F\)，取 \(H_s\) 为所有允许指数的 \(\max(0,E(s,b))\) 的最大值，空集取零。可以枚举所有满足 \(s^{2b}\le M\) 的指数，使用整数幂判定端点。只有在有限段也已证明某项上限时，才可据此过滤该段指数。若各 \(c_j\) 对此素数仍有效，任意满足
\[
2b_0(1-\lambda)\log s\ge
(\gamma+\lambda)\log\frac{s}{s-1}+\sum_j\mu_j c_j
\]
的 \(b_0\) 还允许略去所有 \(b\ge b_0\)。修订稿中以 \(\lfloor\log_3(2b+1)\rfloor\) 首次达标来封尾的表达式会在 \(2b+1=3^k\) 时跳变，首次达标不足以排除后续指数。

对每个真实成分重排 \(E\) 的定义并求和。尾部 \(E\le0\)，有限段每个素数最多取一个指数，因此
\[
\log\prod_{s^{2b}\in U}s^{2b}\ge
\gamma A+\sum_j y_jd_j-\sum_{s\le B}H_s.
\]
证书可用有理乘子和外向舍入对数区间。尾条件用左端上界和右端下界，最终求值用需求项下界和各 \(H_s\) 上界。对偶界的成本只覆盖参与该界的成分，与现有[强制素数对偶界](ForcedPrimeDualCuts.md)及[精确计价](../Research/ExactPricing2400/LinearPilot/Proof.md)比较时须固定同一已知因子和余块。

### 匿名 Euler 成分

若 \(q\) 未单独计价，可让需求 \(A,d_j\) 由 \(U\) 和 \(q^\alpha\) 共同承担。若 \(q\ge q_0\) 且 \(v_{\ell_j}(\sigma(q^\alpha))\le c_j^{\rm E}\) 已由分支保证，以上界额外扣除
\[
\max\!\left(0,(\gamma+\lambda)\log\frac{q_0}{q_0-1}
+\sum_j\mu_j c_j^{\rm E}-(1-\lambda)\log q_0\right).
\]
此时左端同时包含 \(\alpha\log q\)。推导仍用目标素数幂的乘积整除 \(\sigma(q^\alpha)\)，再用 \(\sigma(q^\alpha)<q^\alpha q/(q-1)\)。

对奇素数 \(\ell\ne q\)，\(4\mid\operatorname{ord}_\ell(q)\) 时 \(\ell\nmid\sigma(q^\alpha)\)，因为 \(v_2(\alpha+1)=1\)。当 \(\ell\mid q-1\)，LTE 给出 \(v_\ell(\sigma(q^\alpha))=v_\ell(\alpha+1)\)；若此值为 \(k\)，则 \(\alpha\ge2\ell^k-1\)。在 \(q\equiv1\pmod{12}\) 的分支中，\(q\ge13\) 与 \(13^{2\cdot3^7-1}>M\) 给出 \(v_3(\sigma(q^\alpha))\le6\)。在 \(q\equiv5\pmod{12}\) 的分支中，赋值为 \(v_3(q+1)+v_3(\alpha+1)\)。可按已有约束取得总上界，也可对该赋值分段，为每段分别计算 Euler 惩罚并取最弱下界。直接取通用上限 \(v_\ell(\sigma(q^\alpha))\le v_\ell(N)\) 仍安全。若保留 Euler 在共同对偶界中，其尺寸已经计入左端，应避免额外重复收费。

## 奇赋值核与多个强制成分

令 \(X\) 为若干已固定指数的不同非 Euler 成分之积。则 \(X\mid N\) 和 \(\sigma(X)\mid N\)，因为 \(\sigma(X)\) 为奇数且整除 \(\sigma(N)\)。令
\[
D=\operatorname{lcm}(X,\sigma(X)),\qquad S=\prod_{v_r(D)\text{ 为奇数}}r.
\]
设 \(Q\) 是 \(S\) 中最大的可能 Euler 素因子，若无候选则取 \(1\)。仅凭 Euler 的模 \(4\) 条件，可取 \(S\) 中最大的 \(r\equiv1\pmod4\)。于是
\[
N\ge D\,S/Q.
\]
对每个 \(r\ne q\)，奇数赋值下限 \(v_r(D)\) 至少补一份 \(r\)。若 \(q\) 出现在核中，最多省去一个不超过 \(Q\) 的因子。这是尺寸不等式，直接整除的是按真实 Euler 素数完成奇偶调整的乘积。单成分情形 \(X=p^{2a}\) 时 \(\gcd(X,\sigma(X))=1\)，即得到修订稿的界。合并多个来源应先取 \(\operatorname{lcm}\) 并统一处理奇偶性，不能叠乘各来源的下界。若 \(D\) 尚未完整分解，可对一个经证实的因子 \(D'\mid D\) 应用同一规则。

## 赋值割与结构约束

设 \(w(s,t)=v_t(\sigma(s^{e_s}))\)。对任意素因子集合 \(S_0\)，有
\[
\sum_{s\notin S_0,\,t\in S_0}w(s,t)
=\sum_{t\in S_0}e_t-\sum_{s,t\in S_0}w(s,t).
\]
证明是对 \(\sigma(N)=2N\) 逐目标取赋值。按 \(\log t\) 加权后，左端由外部成分各自的 \(\log(\sigma(s^{e_s})/2^{v_2(\sigma(s^{e_s}))})\) 之和控制。

令 \(E_0\) 为 Euler 素数和所有偶指数至少 \(4\) 的素数，且 \(3\in E_0\)。令 \(x\) 为 \(E_0\) 外那些 \(\sigma(s^2)\) 的素因子全落在 \(E_0\) 的素数个数。其余 \(E_0\) 外素数每颗至少向一个 \(1\bmod3\) 的外部素数供给一单位赋值。这些接收者实际指数为 \(2\)。若其数量为 \(o_1\)，就有 \(2o_1\ge\omega(N)-|E_0|-x\)。每颗接收者同时向 \(3\) 供给一单位，故 \(v_3(N)\ge(\omega(N)-|E_0|-x)/2\)。

对 \(N\le M\) 的假设反例，**至少有两个不同的非 Euler 素数，实际指数均至少为 \(4\)**。McDaniel 排除没有此类成分的情形。Ochem–Zelinsky 预印本定理 1 排除恰有一个的情形，因为其给出 \(3^{23\,000\,000\,000}\mid N\)，而 \(3^{6000}>10^{2400}\)。这条文献约束只可在当前分支已限制全部可能完成方式至多有一个此类成分时用来停止分支。参考 [Ochem–Zelinsky, arXiv:2607.19746v1](https://arxiv.org/abs/2607.19746) 的引言与定理 1。

### 特殊情形的短复验边界

已知 \(3^4\mid N\) 并且其余素因子全都至少为 \(421\) 时，若 \(r_i\) 为从 \(421\) 起的连续素数，则
\[
3^4r_1\prod_{i=2}^{377}r_i^2>10^{2400},
\qquad
\frac32\prod_{i=1}^{376}\frac{r_i}{r_i-1}<2.
\]
第一个比较将 \(3\) 以外的素因子数限制为至多 \(376\)，第二个给出丰度矛盾。独立短证因此只需再证明 \(5\le r<421\) 的 79 个素数均不能整除该类反例。报告提到的 877 节点树及其回放脚本未随稿提供。下列算术入口复验两个乘积、文献指数门槛和 LTE 尺寸截断，因子树覆盖另需证据。

从仓库根目录运行 [精确算术复算](../Research/GeneralTheory2400/CheckBounds.py)。
```sh
python -I -S -B Research/GeneralTheory2400/CheckBounds.py
```

## 实际开放状态验收

固定一个可重放的真实残余状态及其 Euler 条件、禁素、已知赋值、丰度缺口和余块尺寸预算。在相同输入上与现有计价器比较，记录精确下界、超过阈值的分支及其独立证书。修订稿的 E7 是构造需求上的实验，Euler 的赋值上限依赖该实验的前提，结果暂作候选发现参考。
