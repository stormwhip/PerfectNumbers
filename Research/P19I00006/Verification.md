# 冷复验与覆盖

- [历史基线](Baseline.md)重建原始整除分片及其 25 个预算内实际根指数，核对账本双方映射和 38 个首赋值，并冷重放 12 个历史 V22 证书。继承的哈希固定历史批次及未重跑的环节见基线，不将其冒充本轮新增证明。
- 26 个新增完整首纤维由 [覆盖清单](Frontier.json)严格去重；终端所需的 `t=18` 共有 66 个精确卫星指数。[联合复验](Middle/T18/Join.py)冷重放了 61 个原域及五个补充域，得到空补集。
- [独立拒绝测试](Independent/Tests.py)比较 24 个穷举小模型并拒绝 7 个变体；跨实现的 Teichmüller 价格见[独立报告](Independent/Proof.md)。下界决策只用整数或有理数，显示的十进对数仅用于跟踪探索。
- [覆盖账本程序](Ledger.py)核对总验回执，再独立重建两个方向并只移除 `(19,18)` 与 `P19_I00006` 的唯一关联。

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Verify.py --workers 8 --require-complete
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Independent/Replay.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Independent/Tests.py
python -I -S -B Research/P19I00006/Ledger.py
```
