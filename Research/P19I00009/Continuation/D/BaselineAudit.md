# 独立初始审计：`(19,30)` / `P19_I00009`

**仅复核基线，不宣布新增排除。** 本轮读取本地 `HEAD=origin/main=18eececb`；重新请求远端 `main` 时连接被重置，未确认此后有无远端变更。执行了 [精确域重建](../../G/Rebuild.py) 与本目录的[独立集合核对](BaselineSets.py)；总默认重放已由主代理运行，这里未重复，未执行两个昂贵的冷开关或下列历史全套命令。

## 正式账本和数学范围

- [最新状态](../../../../Documentation/CurrentStatus2400.md#L3-L9)引用 [最新正式账本](../../../P19I00006/OpenFrontier.json#L1-L22)，不是仍载于 P19 历史包的 `3040` 账本。两方向关联展开后的集合及长度一致：**3042/3072 闭、30 片开、37 键、24 单键片、40 条边**。较[上一账本](../../../P7I00007/OpenFrontier.json)仅移除 `('P19_I00006',19,18)`。`(19,30)` [仅关联](../../../P19I00006/OpenFrontier.json#L81-L83) `P19_I00009`，该片 [仅余此键](../../../P19I00006/OpenFrontier.json#L248-L253)。LF 归一 SHA-256 `9b01908ef4a80a4fb6f24d5141a67779d87532211aaa768609b384d265bd3eda`。对应的是**历史余域**单键，不是说原始 `exact:false` 分片定义就是这个精确指数。[历史分片快照](../../../NightMerge/Audit.json#L9782-L9793)一度还列指数 92；本审计以正式余域为继承事实，不独立重证明原始分片所有指数。
- 对正整数条件 `σ(N)=2N`、`v19(N)=30`、`N≤10^2400`，即使没写 `odd` 也不多出候选。Euclid–Euler 定理：偶完全数为 `2^(p−1)(2^p−1)` 且 `2^p−1` 为素数，因此 `v19` 至多 1；实际为 0，因为 `2^p=20` 无整数解。其余才使用奇完全数唯一 Euler 行的奇偶限制。根 19 在规范顺序首位，没有前序禁素。
- `T=σ(19^30)`，`f=v_T(N)`；`h=v_{S_f}(N)`，`S_f` 是依 f 而定的认证强制枢轴。[独立域](../../G/Rebuild.py#L127-L172)先重建 23 个首值、严格裸尾 62，以及四个历史活首 `1,2,12,18` 的裸第二域 `53/11/70/80`。算术只保留 `XD≤B`（`D` 为未吸收的奇输出，另核对固定行过量），尾切用严格 `>B`，不给已付底幂重复计价。实跑得 `214→177→154→142→120→118→90→78→53`。

## 默认/冷入口的实际信任边界

| 入口 | 算术重验与继承界限 |
|---|---|
| [默认 Verify](../../Verify.py#L21-L47) | 重建 `G.seconds(registry())`、认证枢轴、检查有限覆盖和继承闭格的坐标约束，比较 `G/SecondBaseline.json`；历史 23 个 h6 三元组只比较两个冻结清单，`v137` 域从冻结清单导入。`G.seconds` 对多数历史排除只做坐标运算，不运行相应叶证明。`BASE` 是报告的冻结基线标记，不是读取当前正式账本的动态校验。 |
| [默认中新闭合](../../Verify.py#L48-L200) | 重新调证书入口，按确切作用域削减 h6 或整格。七个二级扣除都断言作用域和闭合；h48 除检查旧旁路回执集合外，还独立重跑 [紧凑整格证明](../../C/Close48.py#L16-L45)：由 `Linear/Exterior48` 和整数预留重建 `241→204→150→37→0`。旧有限扫描不因默认读回执而算重演。 |
| [`--cold-baseline`](../../Verify.py#L35-L47) | [Root1930/Replay](../../../Dec04Frontier2400/Root1930/Replay.py#L69-L77) 带 `--verify-historical-firsts`，复验 19 个历史首、22 个 stock 二级格和 h8/h12，停在 118；对更早 `37+23+12` 个二级格检查钉住的清单而非重验叶。`118→53` 不在该子命令内，需下节分立入口；集成脚本只比较该子命令的 `first_domain`。另冷验 h6 原网格、Union v2、分立 `KGe16x2` 及历史 [Anchor137](../../G/Anchor137.py)。`UnionH6.py 2` 重验 90 stock 及其新增正面坐标 `axis_add`，但 **初始 44 个 price 清单只读坐标**（[源码](../../../Dec04Frontier2400/PairedAudit/UnionH6.py#L15-L23)）；欲全重演该批，另跑 [Many.py](../../../Dec04Frontier2400/PairedAudit/Many.py#L71-L78)。 |
| [`--cold-h48`](../../Verify.py#L109-L154) | 另行重算旧有限核和各额外选窗，WSL/Linux g++/GMP；重验最后六窗的独立 reciprocal 证书并核对完全覆盖。它不是整批历史回放；默认已经用紧凑证明覆盖该整格。 |

[原包回执](../../ReplayReceipt.json)的 `51s` 集成与后续分立 h32/34/13/9、h72 命令都是历史记录；不可转述为本轮全量冷验。任何成功退出都须读作用域和状态；默认器仍报告 `OPEN`，且在空前沿时要求另审全局账本，不能用退出码认定原命题。

## 118 → 53：可分立重验的命令清单

各命令前缀均为 `python -I -S -B -X int_max_str_digits=0`（Python 3.11+，不开 `-O`）。下列相对参数以 `Research/Dec04Frontier2400/PairedAudit` 为工作目录；也可在根目录使用相应完整路径。不要使用 [PairedAudit/Replay.py 的 `--all`](../../../Dec04Frontier2400/PairedAudit/Replay.py#L9-L18)来代替本表：该入口跨到另一个键，且仍是遗漏 `12:82` 的 54 格版本。

| 阶段/来源 | 命令与绑定 |
|---|---|
| 整格 V22，5 个 lead 树 | `../Root1930/LeadCells/Check.py` 绑定确切三行且输出 scope 列表：`1:40,12:46,18:37/84/100`；也可用独立 [Stock.py](../../../Dec04Frontier2400/PairedAudit/Stock.py)，但其 `2:10` 最后子格**不**是独自覆盖整格的证明。 |
| 整格 V22，4 个 f2 树 | 分跑 [H1Check.py](../../../Dec04Frontier2400/Root1930/Paired/H1Check.py)、[GridCheck.py](../../../Dec04Frontier2400/Root1930/Paired/GridCheck.py)、[Complete4.py](../../../Dec04Frontier2400/Root1930/Paired/Complete4.py)、[Check.py](../../../Dec04Frontier2400/Root1930/Paired/Check.py)（都在 `../Root1930/Paired/` 且无参数），或该目录的 [Frontier.py](../../../Dec04Frontier2400/Root1930/Paired/Frontier.py) 无参（会重复历史 118）。`2:4` 把 21 个证明绑定到实际开态（325,451 闭 / 0 开）；`2:10` 的完整检查把最后高度 2 与 `F2H10/Check.py` 的其余 15 个高度连到严格尾。不得用 `Check.py --prefix`。 |
| 15 个配对价格；7 个所有者价格 | [PairPrice.py](../../../Dec04Frontier2400/PairedAudit/PairPrice.py) `1:78 1:88 12:100 12:102 12:112 18:33 18:37 18:60 18:66 18:70 18:72 18:78 18:84 18:88 18:100`；[Owners.py](../../../Dec04Frontier2400/PairedAudit/Owners.py) 无参，覆盖 `1:66/72,18:25/40/42/46/58`。三项价格与树重合 `18:37/84/100`，故与上两行的 9 树并集为 `15+7+9−3=28`，余 90。 |
| 7 个强制分裂；1 卫星；2 独立森林 | [SplitOwner.py](../../../Dec04Frontier2400/PairedAudit/SplitOwner.py) 参数依次为 `../Root1930/LeadCells/Split/` 下 `F12_96.json F1_70.json F18_54.json F18_52.json F18_36.json F18_50.json F18_30.json`（每个文件均需目录前缀）。[Satellite.py](../../../Dec04Frontier2400/PairedAudit/Satellite.py) 参数 `../Root1930/LeadCells/Satellite/F1_68.json`。 [Forest.py](../../../Dec04Frontier2400/PairedAudit/Forest.py) 参数 `../Root1930/LeadCells/Forest/F1_62.json ../Root1930/LeadCells/Forest/F18_21.json`。 |
| 2 个完整联合分裂 | [JointSplits.py](../../../Dec04Frontier2400/PairedAudit/JointSplits.py) 明传 `12:80 12:82`（无参不会运行）；或 [LeadCells/JointSplits.py](../../../Dec04Frontier2400/Root1930/LeadCells/JointSplits.py) 无参。含前行这批净除 12，余 78。`12:80` 的价格最低十进制 floor 为 2400，实际证据仍是严格精确不等式。 |
| 整 `f=1` 无阶排除 | [FirstOdd.py](../../../Dec04Frontier2400/PairedAudit/FirstOdd.py) 或 [F1Obstruction.py](../../../Dec04Frontier2400/Root1930/LeadCells/F1Obstruction.py) 无参；`T^1` 已占 Euler 槽，`r=327689` 固定入流一次，普通行不可能再贡献 r。这排除所有余下的 25 个 f1 二级格，不重复算作 25 个新的首纤维。 |

若还要求 `214→142` 的三批继承二级叶算术，须另外按 [HistoricalReplay.json](../../../Dec04Frontier2400/Root1930/HistoricalReplay.json#L4-L9)在根运行 `Research/FlashOvernight2400/Keys1930/Verify1930.py`、`Research/Dec02Frontier2400/NineteenDomains/Verify.py`、`Research/Dec02Frontier2400/NineteenDomains/VerifyGrow.py GrowthCertsV2.json`；历史 19 个整首也有该清单首行的独立命令。本轮未重跑该组。

## 两个不能相加的覆盖集合

- 整二级：`53 = 1+32+20`；整格差 `[(12,72),(12,78),(18,9),(18,13),(18,32),(18,34),(18,48)]`，余 **46 = 1+30+15**。`f=2` 的唯一第二格仍是 h6。`[f,h]` 作用域不接受第三层的局部结果直接抵账。
- h6：仅固定 `19^30,T^2,S_2^6`，再固定锚素底 `A=43534329360652033` 的指数 a，及依 a 的次素底 r 的指数 b；原三元组是 `(a,r,b)` 并非任何 h。历史原网格从 74820 闭/176 开进入 `176−(90+44−26)−44−1=23`，最后 `−1` 是独立的 `(16,187304926621,2)`，不是两条仍需分裂 `v137` 的 `b=16,18`。六个新增整三元组的精确差为 `(2,719850697,10/40/42)`、`(16,187304926621,16/18)`、`(22,47,16)`。因此 **17 = 11+0+6**；锚 2 的余 b 为 `2,4,6,8,12,20,24,26,28,30,36`，锚 22 的余 b 为 `2,4,6,8,10,12`。两个锚 16 的全部 v137 后代闭合以后各升格一次；其 v137 子态不另抵账。两份冻结清单差与轻量脚本一致，但这不是叶证明的另一次运行。

## 一个低成本可迁移方法：floor-sum 乘积窗

参考 [AtCoder AC Library 公共说明](https://atcoder.github.io/ac-library/production/document_en/math.html#floor_sum) 的 Euclidean floor-sum 算法（对数轮数）；**不直接用它的固定宽度 API**：`n,m<2^32` 且溢出仅给 `mod 2^64`，而这里需要大整数准确零判。项目已有[任意精度独立实现](../../B/H72V2Child2Phi13Square.py#L13-L42)，在 h72 最后的 22 个 Φ13 窗口已用过，不把方法重新计作新排除。

可优先给一个已认证的窄 CRT 余窗做守卫检查：若已证明正因子及其余因子必分别落在 `r=lo+mx`、`Z/r=cl+my` 的有限区间，则精确乘积强制 `lo·y+cl·x≡(Z−lo·cl)/m (mod m)`。当 `lo` 可逆时得到 `y≡ax+b (mod m)`；`0≤x<n,0≤y<k` 的必要关系数是两个带符号 floor-sum 的差，即使 `k>m` 仍可作逐 x 的 y 解计数（不再是 0/1 指示）。若 `g=gcd(lo,m)>1`，须先解 `cl·x≡Δ (mod g)`，将可行 x 压成一个数列，再对除以 g 的模 `m/g` 计数；不能直接反演。零证只排该确切角色/窗；非零只是松弛残余，不证明实际乘积、素性或候选 N。没有经过认证的共模双边窗时不值得盲搬，也不建议重跑昂贵计算。
