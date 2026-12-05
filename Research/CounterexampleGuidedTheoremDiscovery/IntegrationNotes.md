# CGTD 与既有证明工具：只读集成审计

基线检出 `7f68cebca634707909ca48dd8757ea0db103fcec`。只读审计与有界 smoke；不修改证明引擎、任何旧证书或账本。本说明所称“真状态”意为**源证据支持的奇完全数条件作用域**，不是数值可行性、更不是找到了奇完全数。

## 1. 状态分层与实样本

正式基线是 [P19I00006/OpenFrontier.json](../P19I00006/OpenFrontier.json#L1-L22)：**3,042/3,072** 分片闭合，**30** 开放分片、**37** 不同开放精确键、**24** 开放单键片、**40** 片—键关联，全局仍 `INCOMPLETE_FRONTIER`。[Ledger.py](../P19I00006/Ledger.py#L26-L76) 默认不写入：核验历史正反映射、固定收据和目录，回算唯一已证明的 `(19,18)` / `P19_I00006` 删除并比对签入账本；不重新运行每个底层算术证明。不要传 `--write`。历史 V22/V23 目录的分片数只属于各自冻结快照。

| 样本 | 语义、证据与已验证边界 |
| --- | --- |
| `(19,30):f=12,h=42` | 真实尚余的二格根；[Handoff](../P19I00009/Handoff.md#L3-L18) 只记录子路径推进，**整格仍开**。V23 按历史二格重建 exact 为 `(19,30),(243270318891483838103593381595151809701,12),(130027,42)`，无额外 bans / presences；大底由离线 ECPP 注册表认证。V23 上整个二格 `OPEN` 不报告最新已排子枝，也不等同挑出一个具体最新余叶。 |
| `(19,30):f=18,h=6` | 可以在 stock V23 重现 `OPEN`，**不是当前真开放二格**。其 [Pilot](../OpenSourceSolverResearch/ProofTreeV23/Pilot.py#L15-L37) 读历史 [Coverage](../P19I00009/Coverage.json)，不是有后续增量的 [LocalFrontier](../P19I00009/LocalFrontier.json) 或 Handoff。Handoff 的阶段交接为 12 格：`2:[6]`、`12:[2,4,6,8,10,30,40,42]`、`18:[1,2,4]`；`(2,6)` 另有 3 个原三元组，不可和二格数相加。整包未重放完成，`(19,30)` / `P19_I00009` 没有登记闭合。 |
| `(3,12):B`，有序子支 47 | [B 根](../OpenSourceSolverResearch/Closure/Readme.md#L1-L14) 要求精确 `3^12,398581^108,797161^1`，禁 `{7,11,13,19,31}`，Euler 固定 `797161`；固定行之外要补到 `3` 的 **12** 和 `398581` 的 **107**。子支是 `present=47`，另禁 `{5,17,23,29,37,41,43}`（只禁更早**列表项**）。[Edge47 独立复核](../OpenSourceSolverResearch/CrossKeyAOE/Edge47/Replay.py#L27-L55) 从覆盖域计算 352 个偶指数，直拒 198；余 154 中三种同域松弛各排 86/138/151，**不相加**。子支仍余 `47^18,47^30,47^42`，B 仍为 14/22 个整有序子支已闭，首纤维/键/分片增量均零。 |
| `(7,12):f=42,j=2,v₃=8,h=166` | [V22 exact seed](../ProofTreeV22/Certificates/Seven4228H166Seed.txt) 的真实、**已闭**历史回归。归档 V22 `PROVED`（32 节点 / 26 闭叶）；V23 浅预算 `OPEN`，说明运行状态不能顶替源余集。 |
| `(3,6):B2-108,q=277,α=237` | [V23 一节点回归](../OpenSourceSolverResearch/ProofTreeV23/RegressionProof.json)，是已有的精确 Euler 对证书，并非开放状态、整分支或新进展。最小充分 exact 为 `277^237,398581^108`。 |
| `(13,6):f=4,126,130` | [ExactPricing](../ExactPricing2400/Proof.md#L13-L19) 的三条真实旧快照未决首纤维。精确 `13^6,5229043^f`，禁 `{7,11,19,31}`；同林严格下界虽提高，未达到 `10^2400`。分支局部或外位 Euler 价格变强不保证所有 Euler 情形取最小后仍提高。 |
| `P19_I00000` 五键 | [Guards/OpenRoots.py](../OpenSourceSolverResearch/CrossKeyAOE/Guards/OpenRoots.py#L12-L53) 按逐键首域减具名已排举证重建根：`e=2/8/14/20/32` 对应 `272/154/92/74/38` 根、共 **630**。六条历史丰度守卫、同输入 stock 最小丰度、直算矛盾均零命中；没有测这些根的后代。同一工作另有 151 棵**已闭历史树** / 11,029 节点 / 42 个命中，全部是原有已闭叶；不可作为新剪枝，也不可与 630 根合并计数。 |

## 2. 无需改引擎的接口与信任边界

- **优先用 V22 独立重放导出。** [Verify.py CLI](../ProofTreeV22/Verify.py#L1295-L1335) 的 `--summary` 原生输出 JSON：`status,closed_leaves,open_leaves,operators,open_queries[{line,depth,exact,present,ban}]`；大素数另带 `--prime-registry <registry.json>`。`line` 是 1-based **证书节点序号**，不计 `V22CERT1` 头（实际文本行 `line+1`）。保持 seed、cert、registry 的来源、摘要，复制 seed 中的独立 `bound`。返回码 `0` 同时包含 `PROVED` 和 `OPEN`；非零 `INVALID` 不产生样本。原生发现端退出 `3` 意味留有工作，不能单凭它替代 checker；`0` 也是待独立验证的候选。
- **大树返回状态用只读回调。** [verify_summary](../ProofTreeV22/Verify.py#L1016-L1063) 可 `collect_open=False, open_selector=callback`，回调收到 `(node_ordinal, depth, State)`，免把全树开叶复制进 Summary；暂存到本轮研究内存或临时文件，**整个**重放成功后发布，否则丢弃。即使语法 `OPEN` 有效，V22 在此叶未运行 `_arithmetic`，故不声称连局部算术也一致。对照 [Run.py 的续接规约](../ProofTreeV22/Readme.md#L39-L57)：验旧证书、冷验每个替换叶、再验完整树绑定原 seed；中断的前序串不接入。
- **V23 为实验性有限投影。** [Search.py](../OpenSourceSolverResearch/ProofTreeV23/Search.py#L120-L135) 收查询路径和独立输出路径，查询模式 `digits,registry,scopes`；每个 scope 仅 `rows,ban,present`，素数表有序去重。精确行（不同于“至少”）允许用它的完整 `σ(p^a)`；只给 lower-bound/存在不允许据此填成 exact。分裂要保留可选缺席、全部尺寸内允许指数，以及未指派 Euler 的可能位置。 [Check.py](../OpenSourceSolverResearch/ProofTreeV23/Check.py#L90-L177) 独立绑定 query SHA-256、重建指数覆盖，按 `PROVED/OPEN` 回报；不直接回报各开放叶状态。如需导出，宜先跑 `Check.py`，再在研究胶水用**相同** `scope/domain/child` 重建叶；不能解析树里出现的 prime/指数当作正式余集。Checker 帽：24 MB / 100,000 节点 / 64 级 / rough 100,000 / digits 2400；节点预算不是时间预算。`--rough 500` 是算术试除参数，搜索找轴另有 `max(rough,2000)`；Pilot 的多 `--match` 是前缀 OR，对实际 scope 个数和 ID 做断言。
- **精确工具独立；切勿把权重搜索当证书。** [ExactPricing/Verify.py](../ExactPricing2400/Verify.py#L64-L112) 验证 LF 规范摘要绑定的冻结森林/权重/同林对照，严格判 `value > Q·upper(log(B))`；[TestCore.py](../ExactPricing2400/TestCore.py) 只是算术单测。正反向 signed 目标使用正确区间方向，普通高指数尾与整体未命名尾须保守覆盖；外位 Euler 保留唯一槽且不默认其为偶数。共同枢轴只允许共享可独立验的阶、Hensel 同余、验素/整除等证据；不跨键搬运已付余额、Euler 位置、已验闭树或 solver-local clause。[Guard 审计](../OpenSourceSolverResearch/CrossKeyAOE/Guards/Readme.md#L47-L53) 给出 `398581` 共枢轴而不同余额的实反例。
- **安全接入位置。** 先在研究层保存 `(baseline,source+digest,proof horizon,scope,partition,status,exact/present/ban)`，将 `historical_proved`、`open_scope_from_frontier`、`search_budget_open`、`synthetic/relaxation` 分开；候选剪枝计数再分 `match`、同口径 stock 已关、全域重放可关、未验证。只有完整作用域、严格整数矛盾、独立 verifier 和覆盖组合均落实，才可能日后新增 opt-in 算术叶种；此轮不扩展证书 schema、不改引擎、不写正式账本。V22/V23 的 `PROVED` 只对传入的具体条件成立，从叶到父、键、片均需独立全集覆盖。负结果只表示现有规则/数据/预算未排除；局部投影中的反例最多推翻候选蕴涵或某个必要条件，不能证明奇完全数存在。

## 3. 已执行 smoke 与扩展预算

从仓库根，Windows Python 3.11.9，`-I -S -B`，不加 `-O`。以下既有入口不写工作树，避免传 Pilot `--output` 或账本/守卫 `--write`：

```text
python -I -S -B Research/P19I00006/Ledger.py
python -I -S -B Research/OpenSourceSolverResearch/ProofTreeV23/TestIndependent.py
python -I -S -B Research/OpenSourceSolverResearch/ProofTreeV23/Check.py Research/OpenSourceSolverResearch/ProofTreeV23/RegressionQuery.json Research/OpenSourceSolverResearch/ProofTreeV23/RegressionProof.json
python -I -S -B Research/OpenSourceSolverResearch/ProofTreeV23/Pilot.py --match 19x30.f12.h42 --match 7x12.new7.42-2-8.h166 --match 3x12.B --rough 500 --depth 2 --nodes 150
python -I -S -B Research/ProofTreeV22/Verify.py Research/ProofTreeV22/Certificates/Seven4228H166Seed.txt Research/ProofTreeV22/Certificates/Seven4228H166Compact.txt --summary
python -I -S -B Research/ExactPricing2400/TestCore.py
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Guards/OpenRoots.py
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/Replay.py
```

- 账本 0.153 秒 wall；V23 测试 **16/16**，0.917 秒；冻结单节点回归 `PROVED`，0.168 秒。
- V23 三作用域依次为 P19 仍开放二格、已闭历史 V22 对照、仍开放 B。plain 与 learn（不最小化）各 **30 节点 / 30 次算术 / 4 分轴 / 0 reuse / 2,741 B / 3 OPEN / 0 闭合**，两模式合计 0.328 秒 wall。不同范围的历史 `f18.h6` 控制亦 3 OPEN，但只作陈旧作用域负控制。计时零格仅为 Windows CPU 时钟分辨率，不是零运算成本。
- V22 归档冷验 `PROVED`，6 分裂、26 闭叶、没有开放记录，0.236 秒 wall。ExactPricing 核心单测 PASS，0.143 秒；五键 OpenRoots 重建并比对冻结收据 1.109 CPU 秒 / 1.406 wall 秒。Edge47 冷验 12.234 CPU 秒 / 12.731 wall 秒，余集如上。
- 建议每轮默认串行、核心 smoke 外层给 **10 秒 wall**，Edge47 单独给 **30 秒 wall**；超时记 `budget_open/unknown`，不改证据状态。扩展不是核心 smoke：[V23 17-scope 消融](../OpenSourceSolverResearch/ProofTreeV23/Benchmark.md#L23-L37) `rough=1000,depth=3,nodes=350`，历史 6.61 wall 秒/约 49 MiB，0 scope 闭合但最小化约减证书 29.3%；广跑旧域不可当当前样本。[完整 ExactPricing 冻结 replay](../ExactPricing2400/Proof.md#L53-L63) 历史约 114 秒、无新闭合，专用 replay 预算可给 180 秒；[V22 219 树全包](../ProofTreeV22/Acceptance.md#L19-L24) 历史 322.34 CPU 秒，排除在默认 smoke 外。两者这里未重跑全包。

### 原生 V22 对照：同 seed 可得 `PROVED` 或预算 `OPEN`

在 Ubuntu/WSL、仓库根运行；只写临时目录。fresh C++20/GMP build 实测 25.019 秒 wall（含 WSL 启动，建议预算 60 秒），标准搜索与独立验收合计 0.425 秒 wall。第二条故意缩紧预算；两个模式都不记新进展。

```sh
d=$(mktemp -d)
seed=Research/ProofTreeV22/Certificates/Seven4228H166Seed.txt
c++ -std=c++20 -O2 -Wall -Wextra -Werror Sources/Cpp/ProofTreeV22.cpp -lgmpxx -lgmp -o "$d/ProofTreeV22"
"$d/ProofTreeV22" "$seed" "$d/proved.txt" --nodes 12000 --depth 9 --seconds 3 --trial 20000 --road 200 --price --forest 24 --knapsack 2500 --supply
python3 -I -S -B Research/ProofTreeV22/Verify.py "$seed" "$d/proved.txt" --summary
rc=0; "$d/ProofTreeV22" "$seed" "$d/open.txt" --nodes 1 --depth 0 --seconds 1 --trial 20 || rc=$?
test "$rc" -eq 3 && python3 -I -S -B Research/ProofTreeV22/Verify.py "$seed" "$d/open.txt" --summary
```

标准搜索 `CLOSED_UNVERIFIED` / 32 节点，独立验收 `PROVED`；1 节点控制以搜索退出 3、独立验收退出 0、`status=OPEN` 结束，明确导出 `line=1,depth=0,exact=[[3,8],[7,12],[173,2],[30103,166],[16148168401,42]],present=[],ban=[5,19]`。这是有真实原始输入的**已知可闭**义务，结构化读取成功也不把它升级为正式开放样本。
