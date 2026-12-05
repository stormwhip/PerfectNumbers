# 第四轮：拼接互补证书，定向攻击剩余域

[第三轮基线](../Round3/Seven.md)：规范键 `(7,24)` 的 43 个活首中已完成 34；余 `2,4,8,18,22,30,36,46,52`。其中 `8,22,52` 有严格的部分森林证书，不能按整首计数。

[JoinSeven](JoinSeven.py) 冷验每个新旧森林包，仅当节点的强制枢轴、完整高度域及严格尾界都相同时才递归合并。某节点已有严格整域森林时允许它覆盖该节点的其他细分；不同枢轴的部分证明不能直接拼接。仅在每个实际子域都成为严格叶之后，才把对应首值交给父覆盖层。

```powershell
$d = 'Research/CounterexampleGuidedTheoremDiscovery'
python -I -S -B "$d/Round4/TestJoinSeven.py" -v
$packets = @(6,8,10,12,14,22,24,26,40,42,52,58,60) | ForEach-Object { "$d/Round3/SevenF$_.json" }
python -I -S -B "$d/Round4/JoinSeven.py" --with-key @packets
```

`--with-key` 还冷验历史和第二轮整首，并从相同的完整域扣除合并得到的整首；预期本批 `remaining` 非空，故不宣布键。分片 `P7_I00002` 的另一个规范键 `(7,4)` 并不在此域内，即便合并以后完成 `(7,24)`，也不能用本工具宣布分片。
