# `(31,268)`：严格截断 `q<10^582`

在[二倍阈值](Scaled31Factor2Proof.md)下的三类改进上重算全部 26 个整数窗口，[回执](Scaled31Factor1Coverage.json)全部通过。两类真实圆分源分别有 522 个和 8 个允许商；逐商 Hensel 与返流避免重复计价后，严格下界的十进对数整数部分分别至少为 2414、2415。双向 CRT 的最大窗口完整扫描了 **35,254,754,775** 个主条件候选，没有小模必要条件幸存者。它不是素数启发式，也不把搜索预算内的未决视作排除。

[差集回执](Scaled31Factor1Grid.json)检查到 33 个新的短窗，全部已经包含在此前 66 个加宽窗中，因而不另加格数。不关闭原点、正轴、规范键或分片。

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PNKernelRough
c++ -O3 -std=c++17 FastJoin31.cpp -o /tmp/PNFastJoin31
python -I -S -B -X int_max_str_digits=0 VerifyScaled31.py 1 /tmp/PNKernelRough /tmp/PNScale1.json --fast-join /tmp/PNFastJoin31 --workers 4
python -I -S -B VerifyScaledGrid.py Wider583Coverage.json /tmp/PNScale1Grid.json --factor 1 --workers 4
```
