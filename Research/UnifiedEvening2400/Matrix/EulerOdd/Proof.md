# 枢轴已是 Euler：普通来源联合付价

**定理。** 设奇完全数 $N\le B=10^{2400}$，规范根为 $p$、$p^e\parallel N$，强迫素底 $t$ 的实际指数 $f\equiv t\equiv1\pmod4$。冻结九键首域和其他已定位枢轴的 116 个奇首中，普通来源价格整纤维排除 36 个，再加入真实强迫行及二级子项排除 3 个，**合计 39 个**；另外在其它强迫底重建直接域的 1993 个候选上排除 **1087** 个。两批统计口径不同；没有产生新整键。每一条真素性与精确整除可离线复核。

## 不分解未知输出的证明

记 $G(x,h)=1+x+\cdots+x^h$，$A=G(p,e)$，$a=v_t(A)>0$，$d=f-a$；$X=p^et^f$，$S=A G(t,f)$，$b=v_p(S)\le e$，$D=S/(2p^bt^a)$。两固定行恰一条 Euler，$v_2(S)=1$、$v_t(S)=a$、$(D,X)=1$、$XD\mid N$。其余实际素幂 $r^h$ 均普通，$h$ 正偶，$h+1<5100$；各行给 $t$ 的入量 $j_r=v_t(G(r,h))$ 恰好合计 $d$。同一素底只能出现一次。

取正整数权 $w$，逐一枚举所有 $o=3,5,\ldots,5099$ 且 $o\mid t-1$，要求全部满足 $w\le o-1$。若 $o=\operatorname{ord}_t(r)>1$ 且 $o\mid h+1$，LTE 给 $j_r=v_t(r^o-1)+v_t(h+1)$；若阶 1，则 $j_r=v_t(h+1)$；其它阶无供给。令 $v=v_t(r^o-1)$。所有真亏损 $r^{o-1}<t^{wv}$ 的底必有 $r<t^v$，因此逐深度模 $t^v$ 的全部本原 $o$ 阶根的最小正代表是**穷尽**而非启发式。输出 [根表和损失](Odd.json) 依赖 [Pratt 原件](../../PivotInputs.json) 及 [附加原件](ExtraPratt.json)，递归复核完整 $t-1$ 分解、生成元与全部阶，奇数、非平方及强 Fermat 必要过滤只会保留额外合数。每个可能底只按本底最坏比值 $t^{w\min(v,d)}/r^{o-1}$ 或 1（取大）计一次，乘积 $F$。真实长度 $h+1$ 比 $o$ 多的 $t$-进长度份数 $k$ 至少付 $h-(o-1)\ge t^k-1\ge k(t-1)$；$3^{t-1}\ge t^w$（或 $t>5100$ 不存在长度移位）故足额。可得

$$\prod_{r\ne p,t}r^h\ \ge\ t^{wd}/F,\qquad N\ge X t^{wd}/F.$$

**第二个界不是与第一式相乘。** 实际普通行也逐行满足 $G(r,h)>r^h$；完整乘积 $U=\prod_{r\ne p,t}G(r,h)$ 亦 $\ge t^{wd}/F$，各素数流按不同来源可合法相加。由 $SU=2N$，且 $S/2=D p^bt^a$、$X=p^et^f$，恰得

$$N\ge X D\,t^{(w-1)d}/(p^{e-b}F).$$

[首批核](Check.py)保守用 $p^e$ 代替 $p^{e-b}$；[扩展核](More.py)保留 $b$。取这两个界与 $XD$ 的最大值，整数交叉相乘严格大于 $B$ 方可关闭；不能把三者乘起来。历史基线里有些 $a=1,f=1$ 且完全不需供应，这就是该价几乎无用的一端。

## 哪些是净增，哪些只是另一种分割？

* [证据清单](Net.json)中，九键首域从[旧整数森林](../../../AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json)取 `remaining` 后，减活动账本已接受的一行精确完整纤维，逐项核对[最终签收计数](../../../AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md)。`(7,16)` 单独重建直接域、去旧森林 `cases` 及三个后补；其它指定枢轴以[冻结矩阵](../Keys.md)为准。全部 **116** 个奇首试完，36 个完整排除分为 `(11,4)` 24、`(13,4)` 9、`(13,8)` 3，最低 floor 分别 2450、2612、2472。[其余 80 个首值](Odd.json)只是这个检验不闭合，不是实际余域计数。
* [精确净差检验](NetDelta.py)逐项核对这 36 和根批次 87 个完整偶首均属于**冻结完整首层余表**；`(7,18)` 重建 44 项固定域，减 30 旧森林及 Gemini 的 66。彼此互斥，合计 **123 个不同的 `(p,e,t,f)`**。已与旧整首排除去重，不表示与旧**部分条件叶**完全不重叠；如本批 F 的 `(11,16;60)` 已由这 87 包含，不能再加 1。
* [扩展表](More.json)在 17 个键的 25 个其它强迫素底位置重建全部裸幂预算内奇次数，去禁素/过付/丰度/尺寸直接矛盾后有 **1993** 项，其中 **1087** 项价格排尽，最低 floor 2403。它是相对于**直接算术测试**的增量，绝非历史净增：例如其中 15 项现被 `(19,222)` 整键覆盖。`(7,34)` 的 29、2801、4733 等不同 Euler 身份可以在同一完整首纤维下切有重叠历史证明的域；不与 123 简单相加。来源清单、指数和所有阶见表，每一底须先证素；其余因子不假设素或无平方。

### 进一步：强迫行的净增益（两个其它首值）

[Surplus](Surplus.py)在前 36 个排除以外的 80 支上做一层严格改进。对剥净的 $D$ 中每个已知素因子 $r\le10^5$、$c=v_r(D)$，枚举所有偶 $h\ge c$ 使 $X(D/r^c)r^h\le B$。若 $G(r,h)$ 含禁素或给 $t$ 超过 $d$ 份，舍弃。对其余指数精确取 $m_r=\min_h r^h/t^{w v_t(G(r,h))}$。这些真实底一定在其余普通行中，先从 $F$ 去掉这些底的损失（免于重复把同一底按未知源折让），再直接以 $\prod m_r$ 乘两条**不同的有效界**。$D$ 在第一界没有另收；在第二界是来自两固定行的输出，$m_r$ 估计的是其它行的几何和，而非把同一 $r^h$ 在 $D$ 内外各付一次。

[直接算术第二实现](SurplusAudit.py)对两条阳性逐底严格试除证素，对所有有限 $h$ **不使用 LTE**，直接重建几何和、除尽 $t$、真禁素、求最小分数，再与 F 的独立亏损表接合，确证 `11,4;3221^137` floor 2448 与 `13,4;30941^101` floor 2466。两者均在[旧首域且不在前 36 个](Surplus.json)。另在 `13,4;30941^105`，已证素数 $z=14389183$ 整除 D。若 $v_z=4$，则 $31321\mid G(z,4)$ 是另一强付普通底（不在 D 中），联合净比值的严格下取整为 2404；若 $v_z\ne4$，最低非禁指数至少六，穷尽支下取整 2410。两层按完整几何和、素性与 F 的独立亏损表由 [证书](Child105.py)重建。因此**奇首净排 39；与 87 偶首合计 126**，不含另分割的 1087 条。前文 123 是普通价格子包，不包含这三条改进。

## 双实现验收

从仓库根运行（标准库，禁止 `-O`）：

```text
python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/Matrix/EulerOdd/Check.py
python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/Matrix/EulerOdd/More.py
python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/Matrix/EulerOdd/Audit.py
python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/Matrix/EulerOdd/Audit.py --more
python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/Matrix/EulerOdd/Surplus.py
python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/Matrix/EulerOdd/SurplusAudit.py
python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/Matrix/EulerOdd/Child105.py
python -I -S -B Research/UnifiedEvening2400/Matrix/EulerOdd/NetDelta.py
```

[第二实现](Audit.py)只取正结论的键、底、指数与权，从 F 的 [Teichmüller 提升而非 Newton 提升](../../F/BatchAudit.py)独立重建亏损表、递归素性、全部阶、输出赋值和比较；36 与 1087 均已通过。计数检验与算术检验不同；均未修改 Astra 活动账本。
