# `(31,268)`：严格 Euler 截断 `q<8·10^582`

沿用[整数截止 583 的冻结前提](ThirtyOne583Proof.md)，令 `Q=8·10^582`。以冻结 census 重新生成 23 个窗口。普通窗由[双向 CRT](ReverseJoin31.py)和精确整除检查排尽。对 `(269,19,1)` 放宽枚举预算到三亿，检查全部窗口；预算大并不替代必要条件或整除复验。

在 `(269,11,1)`，仍只剩真实 `(h,d)=(18,19)`。更松的 r 上界下精确检查 `Φ19(r)<191Q`。素因子除 19 外都 `≡1 mod 38`，且 19 为本规范键禁素；`39,77,115,153` 全为合数，无可取素因子。故 `q=Φ19(r)`；Hensel 界仍有 `v31(q+1)≤29`、`v3229(q+1)≤13`。显式乘积 `X·Q³/(4·31^29·3229^13)>10^2400` 完成该窗。

在 `(269,2,1)`，复验器先确认没有真实 `c=2` 的普通非平方发射窗口，只剩三种准确的 `p²u` 来源。第一来源的 `u≤486764644525`，第三来源的 `r≤233664481070`，用重新编译 [粗度扫描](KernelRough.cpp) 彻底排除；剩下的第二来源用 CRT 排尽 `u≤22148093575108`。扫描或反筛失败时复验不接受。

相对于 `10^583` 的冻结 `4001` 搜索，共三个条件坐标进入短窗后被排除：`(181,88),(221,71),(261,54)`。三者**已包含**在[加宽带](WideGridProof.md)的 66 个集合中，故不重复计数；本改进带来严格更紧的上界，而累计双正开放数仍为 23,981（不含独立的后续加宽带）。不关闭原点、正轴或整键。

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PerfectNumbersKernelRough
python -I -S -B -X int_max_str_digits=0 VerifyScaled31.py 8 /tmp/PerfectNumbersKernelRough /tmp/PerfectNumbersScaled31.json --workers 4
python -I -S -B VerifyScaledGrid.py Wider583Coverage.json /tmp/PerfectNumbersScaled31Grid.json --workers 4
```

[完整窗口回执](Scaled31Coverage.json) · [网格差集回执](Scaled31Grid.json)。
