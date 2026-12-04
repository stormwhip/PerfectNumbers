# 冷复验检查点

- 历史覆盖从原始整除分片重建，数值尾、账本双向映射、38 个首值和 12 个历史 V22 证书均已重放。继承历史整键结论的批次及未重跑部分列于[基线](Baseline.md)。
- 综合 `Verify.py` 逐首起独立 Python 进程，重放新增 21 项；最后一行的精确补集与[前沿](Frontier.json)一致为 `1,2,12,16,18`。随后 [独立拒绝测试](Independent/Tests.py)退出 0：24 项小模型穷举对照、7 项变异拒绝。跨实现的 Teichmüller 定价检查见[独立报告](Independent/Proof.md)；对新增 t=36 的 484 边零供应森林另运行 `Large/Replay.py --only 36` 退出 0。
- 适用于下界的数值判断仅使用整数或有理数。显示的十进对数仅用于标记探索进度。
- `Verify.py --partials` 另重放已知的真子域，不将这些结果升级为整首。该可选参数和不带参数的整首覆盖要求独立。
- `t=12` 的[强制卫星完整拆分](Middle/T12.md)已冷重放通过。终行证明 31 个活指数 `2,4,…,62` 全部关闭，补集为空；另两份重叠条件证明不重复计数。

基础命令：

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Verify.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Verify.py --partials
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Independent/Replay.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Independent/Tests.py
```
