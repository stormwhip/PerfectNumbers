# (7,18) 子包 · 根 7 低键攻关

本目录是 (7,18)（单键片 `P7_I00007`）的独立子包：**已排除首值 h=8，余 12 首值，状态 NON_CLOSED**。

* `Proof.md` — 证明/报告；`Summary.json` — 机读摘要；`Residual718.json` — 精确余域表。
* `certs/Closed718_h8.json` — h=8 的完整森林+ECPP 证书（Compose.Forest.lower = exact_leaf = 8103 bit）。
* `certs/ecpp718_subset.json.gz`、`certs/ecpp718_new.json` — 大节点 ECPP 链。
* `certs/Residual718.json` — 每首值 D(h) 分解、最佳森林与诚实缺口。
* 验证：`python -I -S -B -X int_max_str_digits=0 Verify718.py`（离线 stdlib，失败非零）。
* 说明：`Keys7low/` 同时被 keys-7low（(7,16)/(7,24)/(7,4)/(7,6)/(7,10)）使用，其清理覆盖了
  本文档原来的顶层文件；本子包内容从 lead 快照提交 `e8431e0f` 逐字节恢复并复验 PASS。
