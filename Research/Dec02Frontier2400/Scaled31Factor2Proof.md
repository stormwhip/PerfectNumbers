# `(31,268)`：严格截断 `q<2·10^582`

在[四倍截止](Scaled31Factor4Proof.md)后，[三倍](Scaled31Factor3Coverage.json)的 24 窗和[二倍](Scaled31Factor2Coverage.json)的 25 窗均重新完整复验。二倍阈值的 `(269,11,1)` 有 53 个商，逐商 Hensel 后最小严格下界的十进对数整数部分为 2415。`(269,13,2)` 的商不再必为 1：其完全候选是 `1,23,47`；例外因子 23 的重数最多一（LTE），其他因子为 `1 mod 46`。对应的严格下界楼层分别为 2503、2459、2416。`(269,19,1)` 的分段 CRT 合并逐一滤掉 6,796,246,232 个主条件候选，没有次级同余幸存者。

这些窗仍仅是固定 `(31,268)` 规范键下的全 Euler 质数上界，不关闭这个键。网格影响另以[三倍差集](Scaled31Factor3Grid.json)和[二倍差集](Scaled31Factor2Grid.json)重新计算，不把既有加宽窗重复计数。

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PNKernelRough
c++ -O3 -std=c++17 FastJoin31.cpp -o /tmp/PNFastJoin31
python -I -S -B -X int_max_str_digits=0 VerifyScaled31.py 2 /tmp/PNKernelRough /tmp/PNScale2.json --fast-join /tmp/PNFastJoin31 --workers 4
python -I -S -B VerifyScaledGrid.py Wider583Coverage.json /tmp/PNScale2Grid.json --factor 2 --workers 4
```
