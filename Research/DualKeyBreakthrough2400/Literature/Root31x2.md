# 31:2 的十二个历史首值：冻结证据、粗块发射及局部排除

**范围与纠错。** 设奇完全数 $N\le B=10^{2400}$，$31^2\parallel N$，且 $7,11,19$ 均不整除 $N$。$\sigma(31^2)=993=3\cdot331$。令 $331^h\parallel N$。早期[NO-GO 报告](../../AstraFinalAfternoon2400/Overnight31Two/REPORT.md)的12首并非当前余域：[后来的双首证书](../../UnifiedEvening2400/F/Additional.md)已闭172、280，本次实跑[Nested31](../../UnifiedEvening2400/F/Nested31.py)得 2404、2401，限制在最初12首。**本次没有把任何新的整首或整片算作闭合**。早期“192只达978”是旧森林可获的额外倍率上限，不是 $N$ 上界；“280差163”也不是已保存的旧验收下界。

## 一、统一的十二行下界

[基本价格](Root31Arithmetic.py)、[未分解块发行](Root31Emit.py)、[二级枚举](Root31Subrows.py)只用整数和自带的有理数。表为每一整首的统一 $N>10^k$ 指数；取相同域上的最大，不把多列相乘。本轮保守价低于旧未封包森林的行不声称创下最强纪录。$e$ 是本次二级轴最大**已认证**强迫素底 $p$ 的确切指数。`direct` 是本报告定义的直接尺寸、禁素和容量之后二级域，并非历史所有条件的并集。

**最终冻结：10 个未闭首，共 962 个直接二级坐标；排除 380 个，余 582 个。** [逐坐标余域及来源次序](Root31Frozen.json) SHA-256 `4e668007e4d2495692834a012604b91a45f9c32555329b5637089d03f7281e78`。[独立母域检查](Root31Check.py)从几何和与尾界重建 962 项，不把排除数当作母域证明。

| $h$ | $p$ | direct | 排除 / 未排 | $XA$ floor | 平方/裸税/单行发射 | 粗块1/2发行 | 最终统一 $k$ |
|--:|--:|--:|--:|--:|--:|--:|--:|
|4|63601|123|78 / 45|23|38|23|1560|
|6|604842197|61|44 / 17|33|53|33|1995|
|130|77291|47|29 / 18|658|712|813|1967|
|150|2204509363082628799|12|2 / 10|759|905|929|1600|
|172|3152071073|37|不重计|870|899|1074|**2404（既有）**|
|178|3972766097|28|15 / 13|900|929|1111|1796|
|192|3|598|188 / 410|971|990|1209|1220|
|222|80623421|26|3 / 23|1122|1176|1394|1440|
|240|30849553487|14|1 / 13|1212|1328|1506|1593|
|250|39851392489|27|9 / 18|1263|1327|1565|1592|
|280|72048099209171|13|不重计|1414|1456|1751|**2401（既有）**|
|282|1830611537|26|11 / 15|1424|1452|1772|2041|

全表包含 $N>10^{1500}$ 以前已由全局文献覆盖的行；不是用这些小数值替代较强的既有界。数字是具体算法的力量诊断。未封包的旧森林测量由早期报告逐个披露，不能和发行税乘起来。

## 二、粗块、返流、Euler位置与发行净价

固定 $X=31^2 331^h$；$A=3\Phi_{h+1}(331)$，$N=XAH$；$A$ 与 $X$ 互素。本题十二项的 $\ell=h+1$ 都是素数。剥尽 $A$ 中冻结的已验素因子及全重数，余 $Z$。若 $Z>1$，程序检查 $Z$ 非平方，$\ell\nmid Z$ 且在 $1\bmod2\ell$ 的所有整数中至 $10^8$ 逐一试除；故所有未知素因子 $r>10^8$。若 $Z=1$ 不主张任何匿名补价。

**返流与补平方。** 真 Euler $q^\alpha$ 不在固定两底。设 $(q+1)/2=31^i331^jm$，$\gcd(m,X)=1$。两个固定源已经向331供一份，故 $0\le i\le2,0\le j\le h-1$，且 $m\mid H$。$qAH$ 是平方；普通奇重数必须在 $H$ 再付一层。对具名 Euler 位置，只合并已知整除的 `lcm`，未知粗块的大小价和返流价取 `max`，最后对位置取 `min`。若 $q\mid Z$，有 $q=2\cdot31^i331^jm-1\equiv1\bmod\ell$，完整搜索 $m<10^6$ 正反向余数代表，仅确认真整除。若 $Z\equiv3\bmod4$，其奇重数支撑中必有普通素因子 $3\bmod4$，即使 $q$ 内置也不可退款。已知的 31:268 双正净价和小 Euler 门槛没有搬用至本键。

**整块发行引理。** 不因 $Z$ 合数而把它当一个素底。对 $r^c\parallel Z$，令 $r^e\parallel N$。各 $r$ 是两两不同的真实发行者，$e\ge c$。置 $b=v_{331}(\sigma(r^e))\le h-1$，证明
\[
 r^e/331^b\ \ge\ r^{c/2}.
\]
设 $o=\mathrm{ord}_{331}(r)$。$o>1$ 且 $o\mid e+1$ 时，$b=k+v_{331}(e+1)$，$k=v_{331}(r^o-1)$；$o=1$ 时只有 $v_{331}(e+1)$，不返回时 $b=0$。在 $1\le k\le h-1$ 全部模 $331^k$ 的330个单位群 Teichmüller 根上，用唯一简单根 Hensel 提升并真试除 $Z$；若 $r<331^k$，它必须就是最小正代表。没有除 $Z$ 的非平凡代表，故 $331^k\le r$。$e=2$ 的长度3无 LTE；$e\ge4$ 时因 $r>10^8$，$r^{e/2-1}\ge e+1$（初项以后单调），故 $331^b\le r^{e/2}$。最后 $e=1$ 必是 Euler，$r\equiv1\bmod4$；$\operatorname{ord}_r(331)=\ell$ 奇，故 $(331/r)=1$；互反给 $(r/331)=1$。$331\equiv3\bmod4$，所以 $r\not\equiv-1\bmod331$，从而 $b=0$，也成立。

将各真实输出相乘，最多一个是偶数，且吸收在31的总指数至多2。剥去这两固定底后的奇输出积因与固定源相异而整除同一 $H$。所以 $H\ge\sqrt Z/(2\cdot31^2)$，不存在平方自由假设。它和之前的奇重数补齐只对同一个 $H$ 取大。对新的精确底 $p^e$，其列内固定源已供 $c=v_p(A)$，退还最多 $p^{e-c}$ 即能在第三前缀的同一余商继续收该发行价；所有真实 $r\mid Z$ 与 $p$ 不同。输出若与 $Z$ 等共享支撑也仍可计入，因为乘起来的是**不同实际发行源的输出**，不是再添一遍它们的输入。

**重复素因子再提升。** [平方除子核](Root31Coupled.py)检验 $\lambda=24/47$（另对通过的行测试 $13/25$）。若 $c=1$，上段 $331^b\le r^{e/2}$ 且 $e\ge2$ 可直接收 $r$；一次 Euler 无331回流也可收 $r$。若 $c\ge2$ 则 $r^2\mid Z$。普通源的非平凡阶 $o$ 为奇，Euler 内源因上面的互反也只有奇阶。令 $d=\mathrm{den}(\lambda),u=\mathrm{num}(\lambda)$，若 $r^{(d-u)(o-1)}<331^{kd}$ 才可能在最小 $e=o-1$ 亏价。把上述根模 $331^k$ 与 $r=1\bmod 2\ell$ 合并，每类只在 $10^8<r\le\sqrt Z$ 与亏价区间交集内枚举。可改列 $w=Z/r^2$ 的唯一同余类，回代检查整数平方和原类；若两端都超过硬上限则不授予此权重。正向和反向只用无条件整除，不要求分解 $Z$。若 $331^j\mid e+1$，额外的指数预算至少 $330j$，而 $(10^8)^{330(1-\lambda)}>331$，归纳足付 LTE；一阶情形同理。故 $331^b\le r^{(1-\lambda)e}$，得到 $H\ge Z^\lambda/(2\cdot31^2)$。在所有十二项中 $24/47$ 完整通过（6693次候选试除）；$13/25$ 在 $h=130,150,172,178,192$ 等行通过，余大 $h$ 的过长区间**不作证**。[二级退款](Root31Ablate.py)逐坐标给可重放的次级统一价，在192上为1220。

**小底裸税。** 令 $T=10^6$。在 $N\le B$ 下 $>T$ 的素底不超过400个，未列大底的全部丰度至多 $T/(T-400)$。3强制入场；在 $r\le T$、$r\notin\{31,331\}$ 的实际输入总积 $\le10^{20}$ 的反设下，穷举小底真实指数、其真输出的小素因子、单个 Euler 位置以及丰度上界/下界。250节点全败。因此仅把 $10^{20}$ 除以已付 $A$ 的全部小底部分后的严格商记入 $H$。不与粗块整行输出任意相乘。测试 $10^{28}$ 对本松弛未闭，不作为定理。

## 三、可复验的二级排除，不推广为整首

[叶树42项](Root31Leaves.json)、[加深16项](Root31Upgrade.json)、[附加短素因子70项](Root31Rich.json)、[深探31项](Root31Deep.json)构成 **159 个两两不重的二级坐标**。它们的计数以**十个真实未闭首**的直接二级域为母集，互相检查集合差，不把172/280内部冗余计入。树每个内点都是经整除与确定性素性核确认的强迫素底；遍历全部合法确切赋值至首个严格幂尾。命名普通奇重素底同时补层，Euler只许用一次；若候选 Euler 的 $q+1$ 含禁素则不能折扣。精确前缀的已发射输出与未知 Euler 的真实返流只作同一余商的 lcm；已经是源的 Euler 绝不再发一次。丰度上界未够2可否定、已强迫部分下界严格超2也可否定；树的实际检查仅用后者及整数直接矛盾。当程序选择停止探索时保留分支，不用深度上限作反证。

**短例（包含在42项中）**：若 $h=282,e=52,p=1830611537$，107的可能偶指数只有2、4、6、8、10；首个幂尾12的下界 floor2401。仅4未立即排；接着211只有2、4，首个尾6的 floor2404。困难子支 $211^2$ 向13、37各供奇重；因 $(13+1)(37+1)$ 分别含禁素7、19，二底均非 Euler，故相对于实际已付前缀还需同时买入 $13\cdot37$，下界由 floor2398 超到2401。只用[单独40余行证书](Root31Lane.py)及小整数试除，无大素性链、无 factorDB。

**独立具名 Euler 指数剖面（不并入380）。** [逐代表核](Root31EulerCut.py)在偶次二级行选择已强迫且 $q+1$ 无禁素的具名 $q$，遍历所有素数幂指数 $\alpha\equiv1\bmod4$ 到 $X A q^{\alpha-v_q(A)}>B$ 的严格尾。在完整的固定前缀（已包含二级行）之外，再把**真实的** $\sigma(q^\alpha)/2$ 作为不同源加入、返到固定列的份额按真容量扣掉，余列的具名奇重数均需补齐（Euler 已被占）。634个有非空改进的具名三元位置共排除63,957个 $(h,e,q,\alpha)$ 初始尺寸可行点；没有一个位置被全排。这个数既不是二级格数，也没有与380做集合加法。[回执](Root31EulerCut.json)记录每个位置的数目与保留最高指数。

### 命令（仓库根，Python 3.11，开启断言）

```
python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/F/Nested31.py
python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/Literature/Root31Arithmetic.py 20
python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/Literature/Root31Emit.py
python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/Literature/Root31Subrows.py
python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/Literature/Root31Leaves.py
python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/Literature/Root31Upgrade.py
python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/Literature/Root31Lane.py
```

另外执行以下 PowerShell 命令复核改进权、两批短素标签和完整保守森林（每个命令须检查非零退出码）：

```powershell
$d='Research/DualKeyBreakthrough2400/Literature'
foreach($pair in @('47 24','25 13')) { $a,$b=$pair.Split(' '); python -I -S -B -X int_max_str_digits=0 "$d/Root31Coupled.py" $a $b --verify; if($LASTEXITCODE){exit $LASTEXITCODE} }
foreach($f in @('Root31Ablate','Root31Rich','Root31Deep')) { python -I -S -B -X int_max_str_digits=0 "$d/$f.py"; if($LASTEXITCODE){exit $LASTEXITCODE} }
foreach($h in @(4,6,130,150,178,192,222,240,250,282)) {
  python -I -S -B -X int_max_str_digits=0 "$d/Root31Packet.py" $h 48; if($LASTEXITCODE){exit $LASTEXITCODE}
  $n=if($h -in @(150,192,222)){80}else{96}
  python -I -S -B -X int_max_str_digits=0 "$d/Root31Strong.py" $h $n --verify; if($LASTEXITCODE){exit $LASTEXITCODE}
}
python -I -S -B -X int_max_str_digits=0 "$d/Root31Frozen.py"; if($LASTEXITCODE){exit $LASTEXITCODE}
python -I -S -B -X int_max_str_digits=0 "$d/Root31Check.py"; if($LASTEXITCODE){exit $LASTEXITCODE}
python -I -S -B -X int_max_str_digits=0 "$d/Root31EulerCut.py"
```

[集合汇合](Root31Frozen.py)按同一 $h,p,e$ 做并集；每格多种收入只能取最大，再把整首所有残格取最小。两种森林用独占父子关系，每真节点只有一行、一次输入；所有选中素底互为掩码，剥后的非节点输出才可再乘。精确前缀与强迫新根切断一切进入它们的边；Euler 可在任何根或后代，根本身非 $1\bmod4$ 也允许优惠传到后代。ECPP [打包库](Root31Library.json.gz) SHA-256 `403c33a1247f97032d95f78c8c823c8836e8a1037438d4ac0412640597dd4e1e`；只对实际激活的大素底逐链重放，小标签确定性 MR64。搜索图、在线分解库、未成功的权值和试算用的其他代码不是验收前件。
