# 独立审计自主运行

[审计器](ColdAuditRun.py)不启动搜索，也不信任搜索的覆盖结论。它从 Git 对象重算源码哈希、重建旧规范域、检查没有附加因子书或森林、校验包清单并重新冷验每个包，最后重算完整规范覆盖。运行痕迹的一致性不是对现实中操作人的密码学证明；来源保证依赖受控入口使用空目录启动，以及搜索源码本身无外部辅助输入。

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round8/ColdAuditRun.py $out
```

`$out` 必须是[冻结自主入口](../Round7/AutoRun.py)创建且完成的运行目录。不能把[辅助覆盖](../Round6/README.md)放入此目录伪装为自主结果。

[继续计划](ResumeFrontier.py)仍先冷验原运行。它把尚未尝试的原首值恢复为整个首纤维，把部分证书留下的路径恢复为精确前缀；不读未验算的搜索试验和候选。它只输出计划，目前不会自动宣布第二次运行的合并成果。

冻结提交 `714b4cc7` 的[自主试跑收据](FrozenPilot/RunReceipt.json)独立于辅助路径，记录六个已冷验输出，其中 [f=24](FrozenPilot/Artifacts/AutoSearchPacketF24N10.json)覆盖整首。故从历史 24/43 到自主 **25/43**，不宣称整键。输入、预算、停止原因以及逐节点决策见[程序日志](FrozenPilot/Artifacts/AutoSearchReport.json)。可在仓库根以 `Round8/FrozenPilot` 的实际路径作为审计入口参数。
