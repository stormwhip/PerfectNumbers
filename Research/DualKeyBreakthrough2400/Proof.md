# 本轮定理、引理与状态

冻结基线 `32fec6a0cdc70ac96ed735ed4d9f33f792b2554b`。以下每条都给出假设、结论、证书与复验入口。**本轮不包含任何 `PROVED_FULL_KEY`。**

## 零、状态

|ID|陈述|状态|证书|
|---|---|---|---|
|T0|规范分片余集为 3037/3072 闭合、35 开放、44 键、27 单键片、48 关联|`VERIFIED_CONDITIONAL`（冻结域的精确重建，非新键）|[Projection.py](Projection.py)、[V/Frozen.py](V/Frozen.py)|
|T1|**$(7,34)$ 完整排除**：$19\nmid N$、$v_7(N)=34$、$N\le10^{2400}$ 时矛盾；1253 个真第三格全部排尽|`PROVED_FULL_KEY`|[A/Full734.md](A/Full734.md)、[V/Audit.md](V/Audit.md)|
|T2|$(31,268)$ 在 $\alpha\ge5,i,j>0$ 层余 58 格（V 已核）/ 1/16 保留层余 43 格（作者双核回执）|`VERIFIED_CONDITIONAL` / `CANDIDATE`|[Literature/Report.md](Literature/Report.md)、[Theory/ReserveGrid16.json](Theory/ReserveGrid16.json)|
|T3|EMIT-SQUARE：$q>\max(A,C)\Rightarrow q<10^{602}$（并推到 $10^{592}$）|`PROVED_GENERAL_LEMMA`|[Headroom.py](Headroom.py)、[V/HeadCheck.py](V/HeadCheck.py)|
|T4|Euler 返流—平方补齐联合余商；44 键扫描 27 键 floor 提高、0 闭键|`PROVED_GENERAL_LEMMA`|[Theory/Proof.md](Theory/Proof.md)、[V/TheoryCheck.py](V/TheoryCheck.py)|
|T5|Euler 行移出供给账本后的逐代表必要筛|`PROVED_GENERAL_LEMMA`|[Literature/Report.md](Literature/Report.md)|
|T6|第三真轴完整性与单所有者森林的排除规则|`PROVED_GENERAL_LEMMA`|[A/Report.md](A/Report.md)|

## 一、根七：第三真轴完整性

**设定。** $\sigma(N)=2N$、$19\nmid N$、$v_7(N)=34$。历史把首枢轴 $T=77192844961$ 的 78 个首值压到 6 个、再压到 3 个 $v_T\in\{1,16,22\}$；六个首的 321 个次行余 41。

**引理 1.1（第三轴完整性）。** 固定真前缀 $P=\prod p_i^{e_i}$（含 $7^{34}$ 与 $T^f$、$Q^k$）后，把"下一个真实素赋值"取为该行的第三坐标 $z^j$，其中 $z$ 由 $S=\mathrm{odd}(\sigma(P))$ 剥净固定支持后的 $D$ 的强迫候选给出，且 $j\ge v_z(D)$。则第三坐标的真值集合是有限集合并可由"首个 $P(D/z^{v_z(D)})z^j>B$ + 裸单调幂尾"穷尽枚举；该集合的每个元素对应一个互不相同的完整反例前缀，故**把 1253 个格全部排除即闭合 $(7,34)$**（在规范条件 $19\nmid N$ 下）。

*证明要点。* 对固定 $P$，$N=P\cdot R$ 且 $z^j \| N$。真实要求 $j\ge v_z(D)$，且 $z\notin\{7,T,Q\}$、$z\ne 19$。尺寸给 $z^j \le B/(P\cdot D/z^{v_z(D)})$，故 $j$ 有穷；$I(P)>2$ 与赋值上溢给出直接否决；超过首个越界 $j$ 后 $P(D/z^{v_z(D)})z^j$ 对 $j$ 严格递增，故尾段整体排除。$\square$

**引理 1.2（单所有者森林）。** 在冻结 donor 图中删去所有指向"可能根或固定节点"的箭头后，每个剩余孩子只有一个所有者。于是每棵树的收费可设为：根收 $p^e$ 与剥净**整个全局命名集**后的奇输出；子节点只在真父输出可整除时激活并带下界 $v_u(S)$。各激活来源互异，代价可乘；不同所有权图只能取最大。

*排除。* 78 格由单层守恒排除；348 格由引理 1.2 的森林价格排除；其余各批（172 增强森林、79、51 Graft1、18 Split1、84 Split2、403 Graft2、4 Nested1、8 Split3、3 Four1 与 93 个第四真指数任务）逐步排尽，最终 **40 个真次行全部 $j=\varnothing$**。全部比较为严格整数 $>B$ 或严格有理 $>2$；$v_T=1$ 整首排尽。$\square$

**定理 1.3（整键）。** 设 $N$ 为奇完全数，$N\le10^{2400}$，$19\nmid N$，$v_7(N)=34$，则矛盾。故该规范键完整排除。它所在的两片仍与 $(7,4)$、$(7,24)$、$(7,6)$ 共享，因此**不新增闭片**：登记后 3037/3072 闭合、35 开放、43 个精确键、28 个单键开放片、46 条关联。参见 [A/Full734.md](A/Full734.md) 与 [V/Audit.md](V/Audit.md)。$\square$

## 二、EMIT-SQUARE 引理

完整陈述、假设清单（H1–H5）与证明见 [Headroom.py](Headroom.py) 顶部文档字符串。要点：内部发射者 $r\mid Z$ 给 $c=v_r(Z)$ 与 $k=Z/r^c\ge R$，$k$ 为平方时 $c$ 必奇；结合另一非平方块的补齐 $R$、小底裸输入税 $10^{56}$ 与发射行增量 $r^{h-c}$，必要
$$L\cdot q\cdot 10^{56}\cdot R\cdot \mathrm{layer}\cdot r^{h-c}\le B,\qquad r^{c}\le Z/R^{1+[\text{square}]},$$
再与 $\operatorname{ord}_q(r)=d>1\mid h+1$、$q\mid\Phi_d(r)\le(r+1)^{\varphi(h+1)}$ 联立，逐个 $(c,h,\text{square})$ 反证。有限枚举在 $q=10^{602}$ 处无幸存分支；外部发射者由 $2Lq^2>3B$ 给 $q<10^{446}$。

**可迁移性。** 任何规范键 $(p,e)$ 若其 $\sigma(p^e)$ 剥净小素后留下一个未分解、非平方、$R$-粗的块，且 Euler 素数可能在该块外，则同一模板给出该键的 Euler 素数截断。通用前提 P0–P7、各种替换与禁止事项见 [Theory/Transfer.md](Theory/Transfer.md)；注意单块键只有 $n_{\rm ns}\le1$ 个 $R$，界明显变弱，且 $h=c$ 必须单独枚举。

**边界。** 该引理只给上界，不闭合任何格；$q\le\max(A,C)$ 时不适用。

### 二 A、把截断从 $10^{602}$ 推到 $10^{592}$

EMIT-SQUARE 只用到"$k$ 的粗度"这一条。C 组把 $k$ 的结构也用上，得到更紧的界：

**COFACTOR-POWER 引理。** 设 $q\ge Q>\max(A,C)$，外部发射已排除，内源 $r\mid Z$，$c=v_r(Z)$，$k=Z/r^c>1$。若 $k$ 非平方取 $a=1,y=k$；若 $k$ 平方取 $a=2,y=\sqrt k$（此时 $c$ 必奇）。则 $Z=r^c y^a$，$y\ge R$ 且 $y\equiv1\pmod{2\ell}$。又 $d=\operatorname{ord}_q(r)>1$ 整除 $h+1$，$q\mid\Phi_d(r)$ 给 $r\ge\lfloor(Q-1)^{1/\varphi(d)}\rfloor$。于是
$$r_0^{\,c}R^{a}\le Z,\qquad L\,Q\,10^{56}R^{\,3-a}r_0^{\,h-c}\le B$$
是必要条件。

*证明。* 由 $r\mid Z$、$c=v_r(Z)$，$c\le h$。$k$ 是 $R$-粗合数，故 $y\ge R$（$a=1$ 时 $y=k\ge R$；$a=2$ 时 $y=\sqrt k\ge R$）。$(q+1)/2$ 的模 $2\ell$ 类给 $y\equiv1\pmod{2\ell}$。平方补齐给出 $N\ge Lq\,10^{56}R^{3-a}r^{h-c}$：$R$ 来自另一非平方块，$a=1$ 时再有两个 $R$（$k$ 的奇重核与 $k$ 本身的粗度），$a=2$ 时另有一个 $R$（$k$ 平方使 $r^c$ 更小）。这些因子分别与 $L$、$q$ 及小底集合分离，故可相乘而不重复。$\square$

**为什么更强。** 关键是 $y\equiv1\pmod{2\ell}$ 与 $y^a\mid Z$ 联立后，$y$ 被限制在很短的区间（$r_0^cR^a\le Z$ 给上界），于是可以用若干辅助素数 $t$ 的 $c$ 次幂剩余类做 CRT 精确筛，逐个否定候选 $y$。在 $Q=10^{595}$ 时只余 $A$ 的 $(c,a)=(18,1),(23,1),(25,2),(27,1)$ 四组，全部筛空。

**JOINED-CUT 提升。** 把辅助模数分成两组、各自用 CRT 幂等元映到 $[0,M_1)$、$[0,M_2)$，则 $y$ 的可行集是 $u+v\in[R,U]\cup[M+R,M+U]$，对 $v$ 排序后二分即可取全部匹配而不做笛卡尔乘积。七窗与九窗分别把界降到 $10^{593}$、$10^{592}$，末筛分别余 84 与 347 次真实整除检查，全部为假。

证书：[PowerCofactor.py](Theory/PowerCofactor.py)、[JoinedCut.py](Theory/JoinedCut.py)、[WholeGrid.py](Theory/WholeGrid.py)；独立核验：[V/PowerCheck.py](V/PowerCheck.py)、[V/JoinCheck.py](V/JoinCheck.py)、[V/Domain31.py](V/Domain31.py)。完整推导见 [Theory/Order.md](Theory/Order.md)。

**新颖性边界（务必如实标注）。** 用"$q$ 为素数"的假设枚举 $d$ 阶元、再对候选作全阶群检验，**不是**本项目首创：历史 [JointFrontier2400/Agents/C/Proof.md](../../JointFrontier2400/Agents/C/Proof.md) 已对 $(3,856)$ 的外部 CRT 候选用过同一手法。本轮真正新增的是 (i) 把"余因子是 $c$ 次幂"这一结构（有界 $y=r^c$）接进该检验，从而不必分解母块；(ii) 在 $(31,268)$ 上给出**无需任何因子分解**的新数值截断 $10^{592}$。不要把它报成"全项目首次"。

## 三、Euler 返流—平方补齐联合余商（C）

完整陈述见 [Theory/Proof.md](Theory/Proof.md)。核心：$(q+1)/2=tm$，$t$ 为已知支持部、$m$ 与 $X$ 互素；则 $m\mid H$ 且 $qAH$ 为完全平方，故 $A$ 的每个非 $q$ 奇重素数都须再整除 $H$。对同一 Euler 位置，奇重块补齐的下界与 $m$ 的下界约束**同一个** $H$，只能取 max，**不可相乘**；不同位置取最小值。

**批量扫描。** 44 键各自重构 $A=\prod_{d\mid e+1,d>1}\Phi_d(p)$，剥尽 $\le 10^5$ 的素数，余块两两互素由计算确认；对可折扣粗块用 $t=p^s$、$q\mid b$、$m<M=5000$ 的必要条件做正/反向枚举（反向用 $k=b/q\equiv-b\pmod{2t}$ 的短区间完整枚举），不以 probable prime 作排除。结果：**27 键的普通前缀整数 floor 严格提高，0 键闭合**。见 [Theory/Scan.json](Theory/Scan.json)。

## 四、(31,268) 的高次双正层

**设定。** $7,11,19\nmid N$、$31^{268}\parallel N$、$3229^{102}\parallel N$、$X=31^{268}3229^{102}$、$A=\Phi_{269}(31)/3229$、$C=\Phi_{103}(3229)$、$D=AC$、$L=XD$。Euler 成分 $q^\alpha$，$i=v_{31}(q+1)$、$j=v_{3229}(q+1)$、$m=31^is^j$。

**引理 4.1（Euler 行移出供给账本）。** 取 $Y=X/s$（已付向 $s$ 的一单位），$\alpha\le 25$ 给 $\gcd((\alpha+1)/2,31s)=1$，故双正点上 LTE 恰给 Euler 行向两靶的总流 $m$；普通非固定行的两靶供给正是 $Y/m$。置 $P=(XH)^{20}(Y/m)^{39}$，$H=10^{42}$ 当 $q>10^8$，否则用近 Euler 净费 $10^{18}$。则任意位置必要
$$P\max(Aq^{20\alpha},Dq^{19\alpha})\le B^{20}U,$$
其中 $U$ 是历史价格对本格剩余容量的上舍入损失。逐代表验 $D\bmod q\ne0$ 时可用更强的 $PDq^{20\alpha}\le B^{20}U$，但**只对该代表**生效，不能当整段尾。

*不重复计价的论证。* $D^{1/20}$ 已从普通母块内源的指数逐行扣出，不假设这些行不向两靶供给；$H$ 只向块外小普通底收 $\max(1,r^h/g^2)$，不向 $q$ 收；Euler 输出只用来减少缺口或触发禁素，从不把整行输出乘入价格。

**引理 4.2（禁素与内位尾）。** $\sigma(q^\alpha)$ 含任一禁素（$7,11,19$）则拒该 $\alpha$；$q=2nm-1$ 且 $\gcd(n,31s)=1$。若 $q>200000$ 且 $q\mid C$，则 $q\ne103$，故 $\operatorname{ord}_q(3229)=103$ 且 $nm\equiv1\pmod{103}$，全部内位候选落在唯一模 206 类。

**结果。** 从冻结 78 格出发，逐 $\alpha$ 余 $58,6,2,0,0,0$；旧证已排 $\alpha\ge29$，故并集 58 且高次双正必 $\alpha\in\{5,9,13\}$。余集：$\alpha=5$ 有 58 格（含 $(1,1)$），$\alpha=9$ 余 $(1,1),(1,2),(2,1),(2,2),(3,1),(4,1)$，$\alpha=13$ 余 $(1,1),(2,1)$。见 [Literature/Euler.json](Literature/Euler.json)。

## 五、明确的非声明

1. 两个目标键都**未**闭合：$(7,34)$ 余 655 个第三真格；$(31,268)$ 的高次双正余 58 格外，$\alpha=1$ 域、单轴域与原点 $(0,0)$ 均未处理。
2. 条件叶、格数与首值数**不可相加**；不同 $\alpha$、不同轴、不同首值都是互不相同的集合。
3. 没有使用 probable prime 作排除；没有把未分解块当作已知因子结构。
4. 旧 `Overnight31268C/REPORT.md` 的 O1 展示式（把固定输入乘到整段 LCM 之外）与旧 `pricebank` 阶分组**均不采用**。
