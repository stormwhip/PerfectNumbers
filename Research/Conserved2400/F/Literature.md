# 原件核验边界

冻结输入中没有 `JointFrontier2400/Agents/F`。实际核对 [B 联合割](../../JointFrontier2400/Agents/B/Proof.md)、[D 原件审计](../../JointFrontier2400/Agents/D/ZhuLi.md)、[V 独立回执](../../JointFrontier2400/Agents/V/Report.md)。本轮另下载三份作者 PDF，提取正文定位定理；未运行两篇实验论文的作者程序，也不重分发论文或提取文字。SHA-256 可复核下载对象：

|原件|SHA-256|核对内容、边界|
|--|--|--|
|[Zhu–Li 2026 v1.0 PDF](https://zenodo.org/records/22005604/files/Hongming_Zhu_Li_Xiuling_Odd_Perfect_Number_Manuscript.pdf?download=1) · [元数据](https://zenodo.org/records/22005604)|`d5cbf1697f24d3d4a521c885eed5f09759117cfc61f75afbe424132c1a270ffe`|Defs 4.1–2 的 `A_ij` 是真素幂源 j 对真素目标 i 的入量；每行和为精确指数 e_i，主对角为零。Thms 4.3–4 仅在完整网络上给强连通、割的入边 `M/gcd(M,σ(M))` 以及出/入比；不把匿名块视为顶点。§10 Result 10.2/Remark 10.3 的 ≥53、≥77 是有限模型候选结论，绝未用于程序或证明。|
|[Ochem–Rao 2012 PDF](https://www.lirmm.fr/~ochem/opn/opn.pdf) · [作者项目页](https://www.lirmm.fr/~ochem/opn/)|`d40f10d66def19738714a074e38e8e58690d1cb12fe01dde94f6d9aad76e93be`|Thm 1 `N>10^1500`；Thms 2–3 为 Ω≥101、最大**素幂成分**>10^62。§2 两种分支不同：精确 `p^a∥N` 可以检查列超容；标准分支只知长度 a+1 整除真长度，可传 σ 的整除，不能传精确赋值。未分解余量粗度服务丰度上界，未完整分解不能当单素。项目页的 2200 不是2012论文的1500结论；不把两种界当能乘额外因子的来源。|
|[Nielsen 2015 作者稿](https://mathdept.byu.edu/~pace/BestBound_web.pdf) · [刊本](https://doi.org/10.1090/S0025-5718-2015-02941-X)|`a06bd4703f523d20025a7ddc574e9683175ba5e5dbcfc000667f1302c1621277`|Lemma 3.3 的目标 q 须是 **<10^4** 的奇素数；p 为奇素数，满足 p^(q−1)≡1 mod q^n，才有 p≥min(q^(n−2),10^1000)，明确例外 (40663372766570611389846294355914421,7)，其模7阶6。不能对 E3 的巨大 Euler q 用此引理，也不能未经减去 LTE 的长度单位就拿整行估计基深。Thm 3.8 给 ω≥10，不给截断图顶点数。对比[2007 作者摘要](https://arxiv.org/abs/math/0602485)，12 个不同素底另须 3∤N。|

我们的外发射终结不用 Nielsen 的巨大目标估计，而在假定 q 素的情形直接构造精确阶子群；也不从完整图强连通性推断该源在图中被枚全。