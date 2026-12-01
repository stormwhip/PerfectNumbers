# 2026-12-02 条件域证书

冻结基线 [`b432094fc9f9811f2a35c4e36bad1884f19ba519`](https://github.com/stormwhip/PerfectNumbers/commit/b432094fc9f9811f2a35c4e36bad1884f19ba519)。本封包是研究增量，不更改正式前沿，不声称证明 $N>10^{2400}$ 或关闭规范片 `P7_I00005`。

## 规范键 `(7,12)`

[冻结余集](../GeminiMorning2400/Key7x12/Residual4.json) 有 154 个展开格与 22 个未展开父前缀。公开 [Gemini 修订回放](../GeminiAppRevision20261201/IndependentReview.md)排除其中两格。离线搜索有 31 份直接森林证书，其中一格和公开修订重复；结构分裂和迁移又给出 6 格（5 份分裂、1 份直接森林）。去重后本封包提交 **36 个相对已公开证书新增的条件格**，其中 `42,10,66` 是相对公开记录新完成的父前缀。与公开证书合取后，余 **116 个展开格（30 个父前缀）和 22 个未展开父前缀**。

[证书](SevenCertificates.json.gz) · [精确覆盖表](SevenCoverage.json) · [复验入口](VerifySeven.py)

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifySeven.py
```

验算器重建每个精确前缀，核查素性、禁素、森林结构、分裂的指数全集及尾段，重放公开的两格并重算余集。每个森林使用独立整数递推与冻结 `Compose.Forest`，严格要求证明叶的未取整下界 $>10^{2400}$。不加载模型也不依赖其分数。本核验依赖冻结的历史父前缀与历史余集；不声称重新核验了全仓库历史。程序拒绝 `python -O`，对使用的 Pocklington 因子表检查因子底互异且累计乘积整除 $n-1$。
