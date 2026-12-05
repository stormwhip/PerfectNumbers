# 第五轮：把回流割移植到余首

[第四轮基线](../Round4/README.md)在规范键 `(7,24)` 下完成 36/43 首。第五轮的[第 46 首整域证明](F46.md)完成另一个整首：两个旧森林叶、四个普通回流割和十个新森林叶合并覆盖全部 16 个二级高度。累计 **37/43**，规范键余 `2,4,18,22,30,36`。

[ReturnThirtySix.py](ReturnThirtySix.py)以 `74567947633` 为已证强制轴，重新枚举 `f=36` 的 46 个相容二级高度及 130 起的裸尾。固定奇高度占用 Euler 槽后，大底 Q 的 35 份缺额须全部由普通行供给。沿用[精确回流下界](../Round4/LowSeven.md#exact-return-and-bounded-negative-result)重新计算，不用任何探索提示；在 13 个真实子域上严格超界。与[原森林](../Round4/CompulsoryF36.json)冷验去重后，新闭合 `5,9,13,21,25,33,37`，因此本轴从 10/46 到 **17/46**。其余 29 项未由这里的两个证书排除。

同一脚本的 `--thirty` 复验 `f=30:g=14` 的丰度反证；强制项同时包含 3 和 5，与 `7^24` 并存超丰度界。保留式森林增长还严格证明 [f18:g8](FocusedF18.json) 和 [f30:g20、30、32](FocusedF30.json)。随后 [f30:g28](NestedF30.json) 的强制第三轴八个高度全部关闭；[f18:g4](NestedF18.json) 仍有两个第三高度未证。与旧覆盖拼接：f18 为 6/13，f30 为 11/19，均未关闭整首。

[联合双目标回流](JointLow.md)在 36 个低首残项上比单目标最大值略强，但没有新关一个二级高度。小底固定后的 1103 个新三级排除是局部算术证据，不能计入整首。

[f22 补证](F22.md)关闭三层 `h=18` 与 `h=4` 下唯一剩余的 `k=2`；与两轮旧包拼接，剩 `g=1:h∈{2,6,10,12}` 四条路径。

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round5/ReturnThirtySix.py
$d = 'Research/CounterexampleGuidedTheoremDiscovery'
$extra = @('F46Upper','F46Lower','F22Packet','FocusedF18','FocusedF30','NestedF18','NestedF30') | ForEach-Object { "$d/Round5/$_.json" }
python -I -S -B "$d/Round4/JoinSeven.py" --with-key --round4 --high-returns @extra
```

下一步先分离 `f22` 的四个弱叶、`f30` 的八个剩余二级高度，以及 `f18:g=4` 的两个三级高度；这些范围均有可重复起点。对 `f2/f4`，联合输入的低下界说明仅增加 Hensel 搜索预算不足，优先把两接收者的圆分输出成本与强制小素底约束结合，独立验证共享源不被双计。
