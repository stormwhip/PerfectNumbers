# Keys13 证明说明 · 根 13 精确键首层纤维

**冻结基线** `4793cb5a3b215cb25e11f051a7e8c4a1281b7575`；分支 `research/flash-overnight-2400`。
**结论 `NON_CLOSED`**：仅新增首层纤维排除，无完整键、无闭片；`INCOMPLETE_FRONTIER` 不变。
所有计数按"键/层"分列，从不相加；所有下界为精确整数，严格 `>10^2400`。

## 1. 对象与状态

规范根序 `(19,7,11,31,13,3,5,17)`；`(13,e)` 精确键（`13^e ∥ N`，`19,7,11,31∤N`）。
`A=σ(13^e)` 完全分解，首枢轴 `q=max prime(A)`：

| 键 | e | A 分解 | q | 精确首值域 | 冻结已闭 | 本轮新闭 | 余域 |
|---|---:|---|---:|---:|---:|---:|---:|
| (13,6) | 6 | 5229043（素） | 5229043 | 50 | 15 | **5** | 30 |
| (13,8) | 8 | 3²·61·1609669 | 1609669 | 89 | 13 | **20** | 56 |
| (13,4) | 4 | 30941（素） | 30941 | 122 | 28 | 0 | 94 |
| (13,2) | 2 | 3·61 | 61 | 297 | 51 | 0 | 246 |

冻结已闭来自 `ForestCoverage.json`（13/13/28/51）+ 冻结嵌套纤维
`Second-13-6-124/150`（(13,6) 另 +2）。域由 `Coverage.py` 从冻结 Git blob
（sha1 校验）重建，与冻结计数逐字段一致。

## 2. 精确状态

首值 `f=v_q(N)`（合法域由 `Coverage.domain` 精确枚举：奇指数至多一个且须
Euler 兼容 `f≡1 mod 4, q≡1 mod 4`；禁 `19,7,11,31`；`σ(X)≤2X`；剥离后
`X·D≤B`）。对每格 `X=13^e·q^f`，`S=σ(X)` 的奇数部分 `σ_odd`，
`D=nonsupport(σ_odd(X),X)`（`ForestReplay.nonsupport` 精确 gcd 剥离），
`base=X·D | N`。每个新闭格的 `(X,D)` 均整数重算入证书。

## 3. 森林下界（冻结递推，双实现）

叶子 `(roots,owners,head)`：
`roots` 为精确 `D` 的可认证素因子（`h_z=v_z(D)` 精确）；`owners` 为单所有者
边 `q→z`，要求 `q | σ_odd(z^f)`（逐边精确 valuation）且 `q∤D`、`q∉X`、`q∉bad`、
素性有确定性证明。
`Compose.Forest` 的递推：根节点取最小精确指数分支（含可选 Euler 位置，
`f≡1 mod 4` 且 `q≡1 mod 4`），分支值 `z^f·nonsupport(σ_odd(z^f),U)·∏子节点`，
尾部用单调 `z^f`；`U=X·D·∏owners`。冻结 `PivotCheck.exact_leaf` 是独立递推。
证书要求 `min(Forest.lower, exact_leaf) > 10^2400`（严格整数比较）。

## 4. 本轮新方法（发现侧，验证侧不变）

witness 引导的最小分支提升：`Forest(record=True)` 记录每节点取到最小的精确指数
选项，`Forest.witness` 给出最小路径；只沿该路径分解 `σ_odd(z^f)` 的 φ 块残块
（WSL 只读 factor bank 因子 + 试除 ≤10^7 + sympy 小残块），把新素根挂为儿子，
使最小分支值上升；`>2^64` 缺证书时用 `EcppGen.make_chain` 现场生成 ECPP 链
（`Keys13/ecpp/`，共 22+ 条）。每格对 `head∈{24,32,48,60}` 取最强整数下界。
例：(13,6) f=156 由两条 83/117 bit 新根链把下界从 7852 抬到 8006 bit 闭合。

## 5. 素证与整除规则

- `<2^64`：确定性 Miller–Rabin（`Coverage.prime64`）。`>2^64`：ECPP 链逐层
  `Compose.pc.level` 回放到 `<2^64` 素尾；或冻结 `Coverage.POCK` /
  `SupplementalPrimes.CERT` 的 Pocklington 链。无 probable prime、无外部数据库。
- 所有整除、`v_z(D)`、`σ(z^f)` valuation、`>10^2400` 比较均精确整数；禁止
  probable prime 作排除；不使用未认证合数的因子结构。

## 6. 余域与障碍（不声明键/片闭合）

- (13,6) 余 30 格，最近 f=130 差 976 bit；f=126 差 1087 bit。f+1 多为素数 ⇒
  `D=Φ_{f+1}(q)` 只有银行/试除给出的小素根，缺少可认证大素根。
- (13,8) 余 56 格（本轮再闭 f=13,105），最近 f=124 差 351 bit、f=133 差 517 bit。
- (13,4) 余 94 格（最近 f=157 差 797 bit）；(13,2) 余 246 格（最近 f=318 差 159 bit）。
- 全键闭合需 50/89/122/297 首值全闭；本轮未达，故 `closedShards=[]`,
  `fullKeysClosed=[]`。

## 7. (13,612)/(13,618) 匿名键

未推进：无新 s 窗口/发射者/EMIT-SQUARE 增量。仅登记冻结已接受线性上界
`(13,612) s≤535`（另有 s≤534 待独立集成）、`(13,618) s≤532` 为**引用**
（见 `ResidualAnonymous.json` 的文件 SHA-256 桥接），不重证、不计闭片。

## 8. 复验

```
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys13/Verify13.py
```
离线 stdlib、失败非零；实测 PASS exit 0（≈1 s）。校验冻结文件 SHA-256、重建四域、
重放两个冻结嵌套纤维、逐证书 `validate_forest` + 双递推 + ECPP 链 + 余域计数，
并断言无完整键/闭片。证书摘要与文件 SHA-256 见 `Summary.json`。
