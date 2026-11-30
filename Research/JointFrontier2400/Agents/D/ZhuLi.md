# Zhu–Li 原文、软件层与等号的实证范围

**只接受可重证的结构等式和下列数据域的独立算术。未执行作者的任何 Python 或可执行文件，未验收最低 E 的齐全性。** [Zenodo 原始记录](https://zenodo.org/records/22005604)与[元数据](https://zenodo.org/api/records/22005604)：Hongming Zhu、Xiuling Li，*Valuation Networks, Order-Filtered Primitive Excess, and Computer-Assisted Obstructions in the Odd Perfect Number Problem*，2026-08-18，v1.0，记录 DOI 10.5281/zenodo.22005604，concept 22005603，API `is_last=true`。v14是归档内部程序版本，并非论文第14版。未同行评议。CC BY-NC-ND 4.0：不重分发改写版、原归档、PDF或提取的文字，本目录只放原创审计与链接。

|官方原件|字节|SHA-256（完全原始字节）|
|---|---:|---|
|[PDF](https://zenodo.org/api/records/22005604/files/Hongming_Zhu_Li_Xiuling_Odd_Perfect_Number_Manuscript.pdf/content)|470674|`d5cbf1697f24d3d4a521c885eed5f09759117cfc61f75afbe424132c1a270ffe`|
|[ZIP](https://zenodo.org/api/records/22005604/files/OPN_Certificates_and_Code_FULL_ENGLISH_TRANSLATED.zip/content)|1420964|`5d0db163efdae1ccde24914fd6e4f193a34cc15ac5267f183ae4298d19f2a950`|

## 可迁移而不依赖程序的命题

* 原文 §4 Defs 4.1/4.2, Thms 4.3/4.4 (pp 5–7)：完整真素数赋值网络，列 j 是真输出，Euler 列除 2，行和为 e_i。顶点子集 S 的乘积 M 是 N 的酉因子。Bin 为 S 的目标从 S 外收到的素幂乘积、Bout 为 S 的源输到 S 外的素幂乘积。按行计数立即有 odd σ(M)=(M/Bin)Bout；Bin=M/gcd(M,σ(M))；Bout 与 M 互素。非空真子集不存在完全孤立的汇强分量。不能把合数余额建成一个真实顶点。
* §5 Thms 5.1/5.2：全图左零向量可使流平衡，Euler 是归一化势唯一最大；不能据截断图求权，§5 Remark 5.3 已说明实数恒等式仍容许模拟解。§6 Thm 6.1 讲二元割，非任意子割都是平方。§9 Lemma 9.2 是目标素数 LTE 的逐边分解，Thm 9.4 是 E=Σ(e−2κ)；κ 数长度 e+1 的有效奇素幂重数（P≠R 且 ord_P(R)|e+1）。§10 Lemma 10.1（a_P+f_P≤e_P）要求已展开与延迟发射是不同的源，不代表不同受者能独立定价。§11 Thm 11.3 的 Fermat 目标普通源只可贡献长度提升，不是完全没有流入。§12 Thm 12.1 的 p_min 是**实际最小**素数，规范根 7 不给 p_min≥7。
* §10 Result 10.2/Remark 10.3 明定候选 E≥53、Λ≥77 依赖已认证的低层、E=49/51 角色语法完备及排尽。E=49,51 作者记录 1097/9722 模板、根筛后91/505、261900/1596489节点。既非整树重放，也不直接减一个规范键。

## 独立复算与源码上的局限

[独立算术](AuditZhuLi.py)只把 SHA 锁定 ZIP 的 v14 包当作数据：检查554份递归素证（小数完全试除；完整的 n−1 素幂分解及 Lucas 见证逐因子核），每一个因素标签都绑定到真素证明，再以实际 σ 幂值（Euler÷2）检查 E49/E51 两缓存的 151/348 行与全部重数，分别174/400种标签。结果成功。检查的是因数数据，而不是求解器执行或模板穷尽。

外包内路径 `08_VERSION_BUNDLES/OPN_DEFERRED_LIFT_CLOSURE_V14_BUNDLE.zip`；其内部 `OPN_V14/certificates/{E49_factor_cache.json,E51_factor_cache.json,OPN_E49_E51_V14_PRIME_CERTIFICATES.json}` 为本核的全部数据。源码行号对应包内 `OPN_V14/scripts/` 下的 `opn_e49_e51_v14_verify.py`, `e49_whole_solver.py`, `e51_whole_solver.py`, `opn_e49_global_closure_explore.py`, `opn_e51_global_closure.py`。

v14 的 `opn_e49_e51_v14_verify.py` 行19–25直接选根筛 JSON 内已列的幸存编号；行28–37回用作者求解器，使用 `/mnt/data` 路径并写报告，不是对根筛及语法的完全独立生成。素证检查与逐行数据检查之间没有显式的标签包含性断言，本审计补了该断言。两个 `*_whole_solver.py` 行64–72捕获任意 RuntimeError 而 verifier 只专门拒绝 `node_limit`；程序依赖本地模块搜索路径，断言不能用 `-O` 运行。作者筛及角色建构还依赖 SymPy 的小整数分解和阶，故“无分解”限大块数据阶段。

**等号问题及限定修补。** 两个 whole_solver 的行75–78及96–99以丰度 ≥2 剪枝，不检查尚有强制的额外成分。若是完整精确支持，I=2 正是真解：这时无条件剪等号是不正确的一般反证规则。最小完美整数6给 I(2)I(3)=2 仅演示数值规则不等价，不是本论文输入、也不是奇完全数反例。若有额外成分，等号仍可正确排除；若无多余成分且丰度**下界**恰2，只有实际以该下界取等才可能还原解。

[标签闭包与容量复算](EqualitySupport.py)不运行原程序，独立证明：对 E=49 与51，若全体支持⊂对应物料标签池且指数均≤55，则该池内**不存在任何完成的奇完全数**。这定界了剪错等号在缓存分支可能产生的影响，不声称两个程序从未遇到非解的等号，更不代表重跑/修好了语法。

1. 初始池取该级完整缓存所有源、所有输出因子，及所有≤55的奇素数（含3）。v14 两个 `*_global_closure*` 行47–63 用 n=3,5,…,55 以及 Euler n=2h, h=1,3,…,27 构造角色；故实际 e≤54、α≤53。`*_whole_solver` 行65–69从3展开，行51–61、84是延迟角色域，行102–111只在已知标签中赋值并添真输出。故**若**计算确实只展开这些缓存行，则在此前任何被错剪的、真正完整的等号解，其全部已知底都在此池内；下界等号但尚需无名额外底则必严格超过2。缺失的缓存、根筛覆盖、被另一个规则剪错都不由这个条件证明挽救。
2. 令 P 为候选池。对每个 p、每个合法 1≤e≤55，剥尽 odd σ(p^e) 与 ∏P 的所有公因数；若无一次能剥至1，则删 p。若存在支持 S⊂P 的真实 OPN，每个真实源都支撑在 S 上，故永不误删，至稳定池以后仍包含 S。两次 176→53、400→115；这只是必要筛，不是空集。
3. 最简单的独立终端：对稳定池中的每个 p，取上步骤允许的 **最大** p^e；将每底的最大值各乘一次。任意真实 N 的每个实际成分逐底受界，缺席则为 1。两个整数乘积的对数下取整仅 **209 / 576**，已与 Ochem–Rao Thm 1 冲突。这条证明甚至无需限制 E、假定 3 出现或强制优惠只能有一次；语法的指数和标签范围仍必须保留。
4. 用作交叉检查的容量界：每个实际普通角色消耗 d=e−2κ≥0、c=v3(σ(p^e))，d+c>0（d=0 仅真平方且底1 mod3；此时 c=1）。只保留整个 odd σ 落池的角色。固定 v3=e3（允许缺席为0）与一个合法 Euler 行；三行中的根3非Euler。余下预算 b=E−d3−dEuler、j=e3−cEuler 分别界住所有未列普通行的 d 和 c 之和。对同一 d,c 保留最大 p^e，按两整数容量做任意重复背包，返回全部真实普通输入乘积的上界 U。重用底、未花满预算均只放宽。故 N≤3^e3 pEuler^α U。完整枚举后整数 floor(log10上界)=181/391，均严格 <10^1500；用已发表 Ochem–Rao Thm 1 排除。没有调用 E≥53 的候选命题，因此无循环。

```text
python -I -S -B AuditZhuLi.py <official-zip>
python -I -S -B EqualitySupport.py <official-zip>
```
