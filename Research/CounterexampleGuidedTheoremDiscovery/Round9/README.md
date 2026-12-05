# 第九轮：先完成协作整键证明

本轮先攻击 `(7,24)` 的四个[协作余首](../Round6/README.md) `2,18,22,36`，暂不以自主搜索覆盖作为进度门槛。新增严格证书须重建实际精确子域并通过两个整数下界实现，随后用[独立合成器](AssistedReplay.py)与旧证书拼接。合成器只接纳已冷验的指定首值；整键验收须使用 `--require-key`，缺任何一条活路径即拒绝。

```powershell
$d = 'Research/CounterexampleGuidedTheoremDiscovery/Round9'
python -I -S -B "$d/AssistedReplay.py" --round9
```

- [f36](AssistThirtySix.md) 已完成整个首纤维：全部 46 个相容二级高度及从 130 起的严格尾均冷验。
- [f22](AssistTwentyTwo.md) 补齐了余下两条路径，两次补证冷验共给 22 个严格叶。累计协作 **41/43**，还剩 `2,18`。
- [f18](AssistEighteen.md) 新闭 `g=2,4,22`，[混合证书](AssistEighteenHighPacket.json)再排尽 `g=16`，余 `6,10,12`。
- [f2](AssistTwo.md) 新闭整个 `g=4` 、[g=12](AssistTwoG12FullPacket.json) 和 [g=2](AssistTwoG2Packet.json)，余 `1,16,18,28`；[g=16 的细分](AssistTwoDeep.md)余四条更深路径，不计作整二级高度。
- [备选 `(13,4)`](Alternative.md) 完成 `f150:h42` 二级子域，未关整首、键或分片。

本轮子智能体与人员协作得到的包不进入自主入口。[冻结自主试跑](../Round8/FrozenPilot/RunReceipt.json)和之后的程序成果维持单独的覆盖口径。即便完成 `(7,24)`，分片 `P7_I00002` 还需其另一个规范键 `(7,4)`。
