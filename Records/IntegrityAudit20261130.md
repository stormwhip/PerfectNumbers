# 主线完整性与可追溯性审计（2026-11-30）

## 审计基线与范围

- 审计提交：[a206881b](https://github.com/stormwhip/PerfectNumbers/commit/a206881b27b73e7a0a63e2b78ade68b574948371)；完整 Git 树未截断。
- 基线文件数 23,165，总 blob 路径字节数 949,953,209（按每个路径计，非 Git 历史或压缩存储量）；35 组相同 blob。
- 当前状态：`INCOMPLETE_FRONTIER`，3,033/3,072 闭合，39 开放分片、48 个精确键、31 个单键开放分片、52 个片—键关联。
- 独立重算冻结余集减去 $(19,222),(19,276)$ 的集合差，与现行账本的正反映射完全一致。闭片恰为 `P19_I00046`、`P19_I00057`。
- 检查核心入口、总证明、计划、研究问题、目录图及发布验收清单的 Markdown 行内相对路径；所检查路径均存在。最新统一复验入口列出的 46 个脚本路径均存在。
- 本次以 Git API 读取树、文本账本并独立计算集合差；没有完整 checkout，也没有实际执行 Python/C++ 冷重放、全仓 Markdown/动态依赖扫描或验证 gzip 内部数据。原发布回执和数学验收范围参见[合并审阅](../Research/UnifiedEvening2400/MergeReview.md)及[发布测试](../Research/UnifiedEvening2400/ReleaseTests.md)。

## 权威数据和证据链

| 对象 | 数学证明、证书与回执 | 复验入口 |
|---|---|---|
| `P19_I00046`，$(19,222)$ | [完整证明](../Research/UnifiedEvening2400/F/Full19.md)、[冷重放日志](../Research/UnifiedEvening2400/F/Full19Replay.txt) | `Verify.py full19` |
| `P19_I00057`，$(19,276)$ | [完整证明](../Research/UnifiedEvening2400/F/Full276.md)、[DAG](../Research/UnifiedEvening2400/Hybrid/Tree276.json.gz)、[独立回执](../Research/UnifiedEvening2400/F/Final276Receipt.json)、[日志](../Research/UnifiedEvening2400/F/Final276Replay.txt) | `Verify.py full276` |
| 条件域 | [结果账本](../Research/UnifiedEvening2400/Results.json)、[覆盖矩阵](../Research/UnifiedEvening2400/MethodCoverage.md)、[总证明](../Research/UnifiedEvening2400/Proof.md) | 按 `Verify.py --list` 选择作用域 |
| 分片投影 | [冻结余集](../Research/AstraFinalAfternoon2400/OpenFrontier.json)、[现行余集](../Research/UnifiedEvening2400/OpenFrontier.json) | `CheckPublishedFrontier.py` |

PR #17 提交 `b8323b31e9b487d138eb7be096db2861c6827ac9`，冻结基线 `e9e164c2790cb203181592acf4382df5c959a789`，合并提交 `dbecf6541ad9180a84617ca21a805cf8fbdc458b`。条件结果独立登记；不得通过相交子域数量推断整键闭合。

## 冻结证据索引

以下是审计基线上各关键文件的 Git blob SHA-1，作为版本追溯标识，非对数学正确性的认证。压缩 DAG 另有结果账本中的 SHA-256。完整文件清单可由基线提交的 Git 树重建。

| 路径 | Git blob SHA-1 |
|---|---|
| [Research/UnifiedEvening2400/OpenFrontier.json](../Research/UnifiedEvening2400/OpenFrontier.json) | `70699280e3abdb484409d2651ec9e87e55b6073c` |
| [Research/UnifiedEvening2400/Results.json](../Research/UnifiedEvening2400/Results.json) | `3f9f518d2f911142efbc185288d0514251aa8b9e` |
| [Research/UnifiedEvening2400/CheckPublishedFrontier.py](../Research/UnifiedEvening2400/CheckPublishedFrontier.py) | `185ed19605b09c4bde503eceb7186266bc901dd7` |
| [Research/UnifiedEvening2400/Verify.py](../Research/UnifiedEvening2400/Verify.py) | `38221952f1287ee5471cdd049627b65166374898` |
| [Research/UnifiedEvening2400/Proof.md](../Research/UnifiedEvening2400/Proof.md) | `4bc00d108f51a4586a0d9e7c80f3a0a5a58d33a9` |
| [Research/UnifiedEvening2400/MethodCoverage.md](../Research/UnifiedEvening2400/MethodCoverage.md) | `ed5c8526ebb15dfe8d0f6cf84a583a190df3e098` |
| [Research/UnifiedEvening2400/MergeReview.md](../Research/UnifiedEvening2400/MergeReview.md) | `c7f4a9115b3f4b9e502080b1550db45fed7315c4` |
| [Research/UnifiedEvening2400/ReleaseTests.md](../Research/UnifiedEvening2400/ReleaseTests.md) | `e86e5fb769edc6a293ae06ffbdb4b845267ba383` |
| [Research/UnifiedEvening2400/F/Full19.py](../Research/UnifiedEvening2400/F/Full19.py) | `32d6a7cedef6bae4171cb9d8ba3ea152e23fd64f` |
| [Research/UnifiedEvening2400/F/Full19.md](../Research/UnifiedEvening2400/F/Full19.md) | `58d6e12fc13f507b4de5ed739b565f4a5c74136d` |
| [Research/UnifiedEvening2400/F/Full19Replay.txt](../Research/UnifiedEvening2400/F/Full19Replay.txt) | `a1efd9455cc72a429e49f1e750aa8bf95277b52d` |
| [Research/UnifiedEvening2400/F/Full276Gate.py](../Research/UnifiedEvening2400/F/Full276Gate.py) | `6704540424bbeb6fe716f34e3effc306112d3e2d` |
| [Research/UnifiedEvening2400/F/Full276.py](../Research/UnifiedEvening2400/F/Full276.py) | `783a131720c4215a8e59f17c9de0174cf79883b9` |
| [Research/UnifiedEvening2400/F/Full276.md](../Research/UnifiedEvening2400/F/Full276.md) | `ed3e5bc0674fbbff16a0670b096dd79a66b4c4f9` |
| [Research/UnifiedEvening2400/F/Final276Receipt.json](../Research/UnifiedEvening2400/F/Final276Receipt.json) | `87319d91f6cd4ba8b757e53f17021162639a65da` |
| [Research/UnifiedEvening2400/F/Final276Replay.txt](../Research/UnifiedEvening2400/F/Final276Replay.txt) | `b2df898360a306ee51427c5003ba62d86ac91d08` |
| [Research/UnifiedEvening2400/Hybrid/Tree276.json.gz](../Research/UnifiedEvening2400/Hybrid/Tree276.json.gz) | `468d510acf0a7d026771f0c0be3c959049892a6d` |
| [Research/AstraFinalAfternoon2400/OpenFrontier.json](../Research/AstraFinalAfternoon2400/OpenFrontier.json) | `8e0b330861a739322955b92cc9437ebd6536a9b7` |
| [Research/AstraFinalAfternoon2400/Results.json](../Research/AstraFinalAfternoon2400/Results.json) | `5a2fcd91adf6f002f38be2ee94cd5adec76437a8` |

## 复验与整理决策

```sh
python -I -S -B Research/UnifiedEvening2400/CheckPublishedFrontier.py
python -I -S -B Research/UnifiedEvening2400/Verify.py ledger negative
python -I -S -B Research/UnifiedEvening2400/Verify.py full19 full276
python Sources/Python/RepositoryStructureChecks.py
```

前两项检查账本、投影与负控，第三项执行最新两个完整键的算术验证，第四项检查文件命名及 Markdown 路径。旧发布报告记录 182 个非规范命名路径和一个 Git 属性文件冲突；原规则保留，完整 checkout 中需逐项处理。相同 blob 在 Git 中已按内容寻址；相同内容不能证明不同路径可以删除。保留全部证书、回执、历史基线、撤回记录及其原路径。整理主线入口与验收索引，不将历史检查点改写为当前统计。全历史冷重放及最终 72 小时验收仍未完成。当前仓库状态见[CurrentStatus2400](../Documentation/CurrentStatus2400.md)，最终发布要求见[ValidationChecklist](ValidationChecklist.md)。
