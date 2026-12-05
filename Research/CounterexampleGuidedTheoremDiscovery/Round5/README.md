# 第五轮：把回流割移植到余首

[第四轮基线](../Round4/README.md)在规范键 `(7,24)` 下完成 36/43 首，余 `2,4,18,22,30,36,46`。

[ReturnThirtySix.py](ReturnThirtySix.py)以 `74567947633` 为已证强制轴，重新枚举 `f=36` 的 46 个相容二级高度及 130 起的裸尾。固定奇高度占用 Euler 槽后，大底 Q 的 35 份缺额须全部由普通行供给。沿用[精确回流下界](../Round4/LowSeven.md#exact-return-and-bounded-negative-result)重新计算，不用任何探索提示；在 13 个真实子域上严格超界。与[原森林](../Round4/CompulsoryF36.json)冷验去重后，新闭合 `5,9,13,21,25,33,37`，因此本轴从 10/46 到 **17/46**。其余 29 项未由这里的两个证书排除。

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round5/ReturnThirtySix.py
```
