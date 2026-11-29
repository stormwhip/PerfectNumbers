# 三高桶中，$3\mid h+1$ 反过来固定 Euler 素数

**命题。** 在规范 $(31,268)$ 的三高桶中，$3^h\parallel N$ 且 $3\mid h+1$ 时，唯一可能的 Euler 素数为 **61**，且 $\alpha\equiv9\pmod{12}$、$\gcd(\alpha+1,5\cdot11\cdot17\cdot23)=1$。因此此处不再需要对一个任意大 Euler 素数构造分支。精确的 3 赋值进一步强制恰有 $h$ 个正类普通平方行。该结论仍不证明这些 $h$ 已全部排除。

**证明。** 在[先前的完整平方链](ThirdBaseThree.md#L73-L90)中，链首 $13\mid N$，$5\nmid N$，唯一 Euler 若不是 61，就只能是 $q=3348577$。下面只需接两条不允许中断的平方行和一个小因子，不需要猜测 $q$ 指数。若为这个 $q$，$q+1\mid\sigma(q^\alpha)$，所以 $a=(q+1)/2=1674289$ 是被迫普通素底。它非 3、31、3229，故只能是 $a^2\parallel N$。又有
\[
 F(a)=3b,\qquad b=934415109937,\qquad 79\mid F(b),\qquad 7\mid F(79).
\]
$a,b,79$ 均有别于 $q$ 及三个高普通基，逐条均须平方，遂强迫禁素 7。整数身份可复核：[a 的公开素数记录](https://factordb.com/api?query=1674289)、[$F(a)$ 的完整因子记录](https://factordb.com/api?query=1674289%5E2%2B1674289%2B1)、[$F(b)$ 因子](https://factordb.com/api?query=934415109937%5E2%2B934415109937%2B1)；实际只用第一项和 $b$ 的素性、$a^2+a+1=3b$ 与最后两个短整除，不使用 $F(b)$ 的其余因子。$a,b$ 都 $<2^{40}$，可用历史确定性 64 位素性实现冷验；本轮只查公开记录，**该两项没有新增独立素性重放**。

因而 $q=61$。若 $3\mid\alpha+1$，则 $F(61)\mid\sigma(61^\alpha)$ 强迫 97，已知链 $97\to3169\to3348577\to3737657091169\to181\to79\to7$ 的中间底此时不能是 61，矛盾。故 $3\nmid\alpha+1$。由[三高行单位守恒](CubicPricing.md#L39-L45)，$U_3(\sigma(61^\alpha))\equiv61\bmod3$。因 $61\equiv1\bmod3$、整个 Euler 输出不含 3，可直接取余得 $\alpha+1\equiv1\bmod3$。联立 $\alpha\equiv1\bmod4$ 得 $\alpha\equiv9\bmod12$。又 $61\equiv1\bmod5$、$5\nmid N$，故 $5\nmid\alpha+1$。此外 $11\mid\alpha+1$ 时，$61\equiv15\pmod{23}$，$15^2\equiv18,15^4\equiv2,15^8\equiv4$，故 $15^{11}\equiv4\cdot18\cdot15\equiv-1\pmod{23}$。$\alpha+1$ 偶，因此 $22\mid\alpha+1$ 强迫 $23\mid\sigma(61^\alpha)$。23 只能平方并发禁素 7，矛盾。再者，$17\mid\alpha+1$ 时必 $34\mid\alpha+1$。[长度 34 的分解](https://factordb.com/api?query=%2861%5E34-1%29%2F60)中只需素数 103：$61^2,61^4,61^8,61^{16}\equiv13,66,30,76\bmod103$，故 $61^{17}\equiv1\pmod{103}$。于是 $103\mid N$，只能取平方，$F(103)=3\cdot3571$；3571 是素数（试除至 59 即可），也只能取平方。因 $3571\equiv132\pmod{181}$，$181\mid F(3571)$，遂接 $181\to79\to7$ 的禁链。故 $17\nmid\alpha+1$。若 $23\mid\alpha+1$，则长度被 46 整除，因 $61^{46}\equiv1\bmod47$ 且 $47\nmid60$，强迫 $47\mid N$。在当前结构中 $47,37$ 必为平方，而 $F(47)=37\cdot61$、$7\mid F(37)$，矛盾。这样 $v_3(\sigma(61^\alpha)/2)=0$，平方行须独自供 $h$ 份 3，每个正类平方恰给一份，负类平方全不给。∎

**范围。** $\alpha=9,21,33,45$ 分别因 $5\mid10$、$11\mid22$、$17\mid34$、$23\mid46$ 已排；首个未由这些因子排去的指数为 57。不许将本稿的 $q=61$ 移用至 $3\nmid h+1$、甚至 $H\ge4$；额外高底能打断这里的强迫平方链。
