# 完整排除 `(19,18)` 并闭合 `P19_I00006`

**结论。** 若奇完全数 $N$ 的规范键为 $(19,18)$，则 $N>10^{2400}$。在同一上界内，原始整除型分片 `P19_I00006` 也无例外。全局奇完全数下界尚未证明；本包仅增加一个完整键和一个完整分片。

## 从原始整除分片到精确键

根 19 在规范根顺序第一位，因此没有规范禁素数。分片谓词是 $19\mid(v_{19}(N)+1)$，不是 $v_{19}(N)=18$。设 $a=v_{19}(N)$。Euler 奇偶性给出 $a$ 偶，因而 $a=18,56,94,\ldots$。因 $19^a\sigma(19^a)\mid N$，只需检查前 25 项；$a\ge 968$ 严格越界。[历史基线](Baseline.md)独立重算算术排除与哈希固定历史账本的差集，留下唯一 $a=18$。历史固定批次的继承范围与重新执行的验证器在该基线逐条区分。

## 首赋值覆盖

$Q=\sigma(19^{18})=109912203092239643840221$ 经离线 ECPP 认证，故 $t=v_Q(N)\ge1$。裸前缀 $19^{18}Q^t$ 在 $t\ge104$ 严格越界。Euler 奇偶性排除 26 项，固定输出和 LCM 尺寸排除 39 项，恰余 38 项。历史 V22 证书逐一重放其中 12 项；[新证书清单](Frontier.json)逐一覆盖其补集 26 项，两集合无交且并集为全部 38 项。[总回执](Receipt.jsonl)确认首赋值补集为空。

最后的 $t=18$ 强制 $S=682621057$ 整除 $N$。由精确算术余下 66 个 $f=v_S(N)$，原 [结构、森林与三级组合](Middle/T18/Proof.md)覆盖 61 项；补上 [1、2](Middle/T18/Low/Proof.md)、[4](Middle/T18/Low4/Proof.md)、[22、30](Middle/T18/High/Proof.md) 五个完整卫星域。$f=22$ 的 65 个活 $v_{28843}$ 一项不余，其中 $e=4$ 用 [高阶子包](Middle/T18/HighBackup/Proof.md)及 [401 根重价](Middle/T18/High401/Proof.md)，$e=66$ 的难格用 46633 的 37 个精确指数。不同深度的真子域不会算作整首：合并器仅在子补集为空时升级。

## 离线复验和账本

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Verify.py --workers 8 --require-complete
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Independent/Tests.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Independent/Replay.py
python -I -S -B Research/P19I00006/Ledger.py
```

素性和输出整除均离线核对，保留所有匿名余料且不假设它们平方自由。条件森林使用实名唯一所有权、实际父指数激活与唯一 Euler 槽，由两套整数计价重算；比较均是严格整数或有理数不等式。FactorDB、本地因子库和 ECM 只用于发现。账本从[前一版主线快照](../P7I00007/OpenFrontier.json)只删除 `(19,18)` 与 `P19_I00006` 的唯一关联；两个映射独立重建。新[开放账本](OpenFrontier.json)为 **3,042/3,072** 闭合、30 个开放分片、37 个开放键、24 个单键分片、40 条分片—键关联。
