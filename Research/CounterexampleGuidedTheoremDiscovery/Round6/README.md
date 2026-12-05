# 第六轮：辅助证明，与自主运行分列

[辅助全域冷验](AssistedUnion.py)合并截至本轮的证书。在前一轮 37/43 基础上，[首值 4](LowFour.md)证明了精确前缀下的禁 3 条件并覆盖全部偶高度；[首值 30](F30.md)补齐八个剩余二级高度，得到 **39/43**。规范键还剩 `2,18,22,36`。其中 [f22 补证](F22Other.md)剩两条路径；[f18 探索](F18Notes.md)尚未产生严格的新覆盖。[f2 定向试验](LowTwo.md)在旧的 26 个二级余项中新增 19 个排除，尚余七项；其中三项另有无因子库的定向复验，不增加覆盖。

本轮结果来自定向人员/子智能体辅助的选择与搜证。逻辑上有效的辅助证书不会被作为自主 CGTD 运行的输入，也不会冒充自主关闭。

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round6/AssistedUnion.py
```
