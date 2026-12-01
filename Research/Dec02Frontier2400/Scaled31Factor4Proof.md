# `(31,268)`：严格截断 `q<4·10^582`

在[原有的 8 倍截止](Scaled31Proof.md)上继续收紧。冻结 census 在新阈值生成 24 个窗，[完整回执](Scaled31Factor4Coverage.json)逐窗独立复验，两个新增难点的排除如下。

- `(269,13,2)` 只有真实发射来源 `(h,d)=(22,23)`。`Φ23(r)/q≤5`，小于最小例外因子 23 和所有 `1 mod 46` 因子，所以商必为 1。对 `Φ23(r)+1` 逐个检查 31、3229 的所有剩余类，无根，返回项与已知两行无重叠。`r^22≥Q/2` 和严格乘积界 `XQ³/4>10^2400` 排除此窗。
- `(269,11,1)` 仍只有 `(18,19)`。商不必为 1；枚举它的全部允许分解（素因子 `1 mod 38`，例外 19 已禁），逐个按 `Φ19(r)+k` 做精确 Hensel 提升。每行将合适的 `r` 区间、返流和原固定项允许的重叠一起计价。
- `(269,19,1)` 双向 CRT 的 Python 组表仍精确；[C++ 区间合并](FastJoin31.cpp)以两个有序列表累加，并以小模余数完整排除 **1,310,147,025** 个满足主条件的候选，Python 最终重查每个幸存者的精确整除（本窗零幸存）。[Python 接口](FastJoin31.py)验证列表范围、唯一性约束及完整退出。五倍阈值的同窗还用纯 Python 独立枚举 771,178,918 个主候选，逐项口径与 C++ 相同。

[网格差集](Scaled31Factor4Grid.json)发现 12 个新的短窗，均已包含在既有 66 个加宽窗口中；不另加格数。不关闭原点、正轴或整键。

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PNKernelRough
c++ -O3 -std=c++17 FastJoin31.cpp -o /tmp/PNFastJoin31
python -I -S -B -X int_max_str_digits=0 VerifyScaled31.py 4 /tmp/PNKernelRough /tmp/PNScale4.json --fast-join /tmp/PNFastJoin31 --workers 4
python -I -S -B VerifyScaledGrid.py Wider583Coverage.json /tmp/PNScale4Grid.json --factor 4 --workers 4
```
