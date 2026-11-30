# Proof.md · FlashOvernight2400 证明与方法摘要

冻结基线 `4793cb5a3b215cb25e11f051a7e8c4a1281b7575`。本页只列本轮新增/实例化的数学命题与证明要点；详细机器证书与逐格数据见各子目录（`Batch/Proof46.md`、`Keys1930/Proof.md`、`Keys3/Proof.md`、`Theory/Theory.md`、`712/Proof.md`）。所有比较为精确整数；尺寸一律严格 `>10^2400`；丰度一律严格有理 `I>2`；不使用 probable prime。

## 0. 共同设置
设 $N$ 为奇完全数，$N\le B=10^{2400}$，$\sigma(N)=2N$。对固定精确前缀 $X=\prod p^{e_p}$（各 $p^{e_p}\parallel N$）：
$S=\operatorname{odd}(\sigma(X))$，$D=\operatorname{nonsupport}(S,X)=S/\gcd(S,X)$，则 $XD\mid N$。唯一 Euler 分量记为 $q^\alpha$（$q\equiv\alpha\equiv1\pmod4$），其余素指数为偶。任何"森林下界"都必须：每个具名素数有确定性素证（$<2^{64}$ 或 ECPP/Pocklington 链）、每条边只用真实整除/真赋值、单所有者、Euler 奇指数至多一次、裸幂尾严格单调。

## 1. 引理 A（粗糙块平方补齐批量引理，CORE-REFLUX 块级推广）
**陈述。** 设 $A=\sigma(p^e)=\prod_{d\mid e+1,d>1}\Phi_d(p)$。剥离 $\le10^5$ 素因子后按圆分指标把 $A$ 分成两两互素的粗块 $b_1,\dots,b_k$。设 $R>10^5$，每个 $b_i$ 已证 $R$-粗（无 $\le R$ 素因子）且非平方。
1. 若 $b_i<R^3$，则 $b_i$ 平方自由，故 $\operatorname{sf}(b_i)=b_i$ 且 $b_i\mid H$（$N=XAH$），除非把至多一个 $\equiv1\pmod4$ 奇重素作 Euler。
2. 否则 $\operatorname{sf}(b_i)\ge a_i=\min\{m\ge R+1:\ m\equiv1\pmod{2d_i}\}$；若 $b_i\equiv3\pmod4$，则其中必有一个 $\equiv3\pmod4$ 的奇重素因子，不能是 Euler，恒留 $H$。
3. 结合唯一 Euler 位置与返流商约束（$q$ 由普通行 $r^f$ 发射时 $(q+1)/2$ 的 $X$-互素部分 $m\mid H$，取 $\operatorname{lcm}$）得
$$N\ \ge\ X\cdot A\cdot h,\qquad h=\min\{\mathcal B,\ \min_{r}\max(\mathcal B/r,\operatorname{lcm}(\mathcal N/r,m_r)),\ \min_i\max(\mathcal B/c_i,m_i)\},$$
其中 $c_i=b_i$ 或 $a_i$，$\mathcal B=\prod_{\text{奇重小素}}r\cdot\prod_i c_i$。
**证明。** $F\sigma(q^\alpha)\mid2N$ 逐列扣除给出 $A$ 的非 $q$ 奇重素因子全部进入 $H$；$R$-粗非平方块的奇重素因子在剥去所有可能的异常素因子（包括整除 $d_i$ 的素数）后，阶恰为 $d_i$，故 $\equiv1\pmod{2d_i}$，于是 1、2 成立；Euler 只可能在至多一个位置，其余下界同时成立，取最小即 3。$\square$
**实例。** 43 个现行精确键：$R=10^8$（算术级数试除证书）、$M=10^7$；**28/43 键 floor 严格提高**（冻结 27/44），最大 $+21$（$(19,32):94\to115$），0 键闭合。证书 `Theory/certs/Scan2.json`；V 逐字段独立复算 PASS。

## 2. 引理 B（Euler-位置分支平方补齐）
**陈述。** 对固定精确状态（前缀 $X$、$D$、已知素因子集），至多一个 $\equiv1\pmod4$ 奇重素可取 Euler 奇指数。把"Euler 在该素 / 不在"显式分成互斥分支；每支内其余 $D$ 的奇重素因子必须取偶指数 $\ge v_D+1$，故
$$N\ \ge\ X\cdot D\cdot\prod_{\text{该支奇重非 Euler}}(r)\cdot\prod_{\text{该支根}} r^{e_r-v_r(D)}.$$
分支下界取最小是完整下界。
**证明。** Euler 唯一定义给出分支覆盖；偶指数补齐是 $\sigma(N)=2N$ 的必要条件（$v_r(\sigma(N))=v_r(N)$）。$\square$
**实例。** $(19,30)$ 的 214 个活格：4 格（冻结）→ **37 格**严格 $>10^{2400}$，余 177；证书 `Keys1930/certs/closed.json`，作者回放和 V 终版独立复算均通过。

## 3. 引理 C（圆分残块新根增强）
**陈述。** 设 $r$ 为 $\varphi_d(t)$（$t$ 为已固定真前缀中的素底）残块中的素因子，且 $r$ 确实整除该残块（精确整除）、$r$ 经素证。则 $r\mid N$。在冻结 `Compose.Forest` 中把 $r$ 作单所有者根：$v_D(r)=1$ 时，普通（非 Euler）指数 $e_r\ge2$，森林对 $r$ 的计价由 $D$ 中的 $r^1$ 变为 $r^{e_r}\cdot\operatorname{odd}(\sigma(r^{e_r}))/\text{已剥}$, 净增益至少 $r^{e_r-1}\ge r$；若 $r\equiv3\pmod4$，则 $e_r$ 为偶数。$e_r\ge4$ 时，素幂增益至少为 $r^3$。$e_r=2$ 时，只有在验证 $\sigma(r^2)$ 的尚未计价部分至少为 $r^2$ 后，才能使用同一增益；也可对此支直接给出逐格下界。
**证明。** 真实整除 + 素证 ⇒ $r\mid\sigma(t^h)\mid2N$（$t^h$ 为精确前缀素幂），$r$ 奇 ⇒ $r\mid N$；Euler 奇指数限制给出指数下界；`Compose.Forest` 只对真实整除的边计价（冻结内核）。$\square$
**实例。** $(19,46)$ $q^6$：57→**45** 无条件余格（12 格闭合，下界 $10^{2401}$–$10^{2678}$）；含 3 条 209/261/311-bit ECPP 链。证书 `Batch/certs/cert46_q6_closed.json`；`VerifyBatch.py` exit 0。

## 4. 引理 D（primitive-emitter 窗排除）
**陈述。** 固定冻结 `Proof856.md` 的 primitive-emitter 定理前提。发射 Euler 素 $q$ 的唯一普通成分 $r^f$ 满足 $d=\operatorname{ord}_q(r)=f+1$ 奇、$3\nmid d$、$d\mid q-1$、$r\ge5$，且
$$r^{d-1}\ \le\ \operatorname{cap}:=\frac{B}{3^{856}\,q\,M[k]}$$
（$M[k]$ 为冻结 3-单位 tariff）。对每个可行 $d$，模 $q$ 的精确 $d$ 阶元只落在 $\varphi(d)$ 个规范残类；若所有残类都给出 $>|\operatorname{cap}^{1/(d-1)}|$ 的最小代表（且 $\operatorname{cap}^{1/(d-1)}<q$），则该 $(m,s)$ 声明窗无发射者。
**证明。** 阶整除与尺寸界来自冻结定理；残类覆盖由有限域乘法群结构（$\mathbb F_q^\times$ 循环，$d\mid q-1$）；$\operatorname{cap}^{1/(d-1)}<q$ 保证残类枚举是全部可能 $r$。$\square$
**实例。** $(3,856)$ E3/外 Euler/$\alpha=1$/$680\le s\le856$ 内 $m\le1001$ 的 **214 个不同素幸存者**全部无发射者（167 个所有阶共 131478 个不同残类超界；47 个无可行阶；$(17,827)$ 的 6 个 7 阶残类 396 位 > 242 位界）。整键仍 `NON_CLOSED`（内部 Euler、$\alpha\ge3$、$m>1001$ 未覆盖）。证书 `Keys3/certs/Emitter856Orders.json`；`Verify3.py` PASS。

## 5. 状态边界（防止误读）
- 本轮**无** `PROVED_FULL_KEY`、**无**新闭片；所有上述结论均为精确子域/格/窗的 `VERIFIED_CONDITIONAL` 或引理实例，**不可相互相加**（不同 $\alpha$、不同首值、不同层、不同键）。
- 完整键需要该键全部真实分支/支持/Euler 位置/无界尾的覆盖；本轮任何键都未达到。
- 1/9 保留层为探索性 CANDIDATE（依赖 CANDIDATE 解析核，纯枚举不可行），不进入任何声明。
- 冻结历史证书/程序未改动；所有新文件仅在 `Research/FlashOvernight2400/`。

## 6. 复验
```text
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Verify.py           # fast: ledger + declared fast verifiers
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Verify.py --full    # + theory/batch-price and frozen baseline fast replay
```
各子目录另有 `VerifyX.py`；V 的独立入口 `V/VerifyAll.py`（`--fast` 跳过慢窗抽样）。
