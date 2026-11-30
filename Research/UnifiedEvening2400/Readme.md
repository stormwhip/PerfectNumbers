# PR #17 研究归档

[现行证明状态](../../Documentation/CurrentStatus2400.md)记录后续进展。

对于奇完全数 \(N\)，本研究证明

\[
v_{19}(N)\in\{222,276\}\quad\Longrightarrow\quad N>10^{2400}.
\]

两个真正的单键分片 `P19_I00046`、`P19_I00057` 因而清空。以冻结 main 为起点，研究分支已有 **3033/3072** 片闭合，尚余 **39** 片、**48** 个不同精确键，其中 **31** 个开放片是单键片。没有假设任意奇完全数都由 19 整除；本分支未证明对所有奇完全数的目标下界。

|想查什么|入口|
|---|---|
|成果、范围与实验失败|[研究报告](ResearchReport.md)|
|已证明的定理、依赖与证明|[证明索引](Proof.md) · [222 完整审查](F/Full19.md) · [276 完整审查](F/Full276.md)|
|逐个核实基线 50 键与现有 48 键|[方法覆盖](MethodCoverage.md) · [冻结矩阵](Matrix/Keys.md) · [现有余域](Matrix/Current.md)|
|精确计数、条件域与可重放数据|[机器账本](Results.json) · [复验边界](ReleaseTests.md)|
|运行验收|[统一入口](Verify.py) · [依赖与运行说明](ReplayScope.md)|
|从哪条路径继续|[下一轮任务](NextPlan.md)|

```bash
python -I -S -B Research/UnifiedEvening2400/Verify.py --list
python -I -S -B Research/UnifiedEvening2400/Verify.py ledger negative
python -I -S -B Research/UnifiedEvening2400/Verify.py full19 full276
```

前两条用于快速检查；只有第三条包含两个完整键的历史与新算术回放。其它研究包可按组运行。验证器使用整数比较，Euler 全域、合法指数与其尾部都不能由人工挑选。历史合并见 [PR #17](https://github.com/stormwhip/PerfectNumbers/pull/17)。
