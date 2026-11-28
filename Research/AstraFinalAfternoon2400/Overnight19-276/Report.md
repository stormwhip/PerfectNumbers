# (19,276) 银行辅助 triage：精确余域与严格障碍图（不闭合）

**任务 task-26。状态：NO-GO / 精确障碍图。** 不关闭 `(19,276)` 键、不关闭任何分片、不新增
已注册条件结论；本目录只提供可机器复验的余域重建、D 分解状态和森林下界。所有新文件仅在
`Research/AstraFinalAfternoon2400/Overnight19-276/`，未编辑共享账本/文档。

## English abstract

Bank-assisted triage of the exact key `(19,276)` (`19^276 || N`, first pivot
`t = 1176672733`, remaining firsts `2,8,16,28`). We independently re-derive the prefix:
`σ(19^276) = 1109 · t · CB` with `v_t = v_1109 = 1` and `CB` a **341-digit composite**
that is not factored anywhere in the repository or the local bank. All four residual
first fibers are reconstructed as exact `Compose.State`s and their compulsory `D` is
analyzed: `f=2` is missing only `CB`; `f=8` is missing `CB` plus a certificate for the
28-digit factor of `Φ_9(t)`; `f=16` is missing `CB` plus certificates for `Q` and `R`
(`Φ_17(t)=Q·R`); `f=28` is missing `CB` plus a 231-digit cofactor of `Φ_29(t)` and a
certificate for `U`. Forest bounds with only in-repo-certifiable roots are floors
**1147, 1357, 1014, 1232** (both `Compose.Forest` and `PivotCheck.exact_leaf` agree),
all far below `10^2400`; no packet is sealed. The current 221 registered conditional
entries (snapshot SHA-256 `465f6342…`) are first-level only; complete-first proofs for
`t^1` and `t^18` subsume all their descendants, and PR #11's withdrawn work is not used.
The obstruction is missing factorization/discovery data, not generic resistance
(`First18` closed with floor 2412 using 6 roots / 551 edges / 39 ECPP while `CB` stayed
anonymous in the base).

---

## 1. 冻结前缀与精确余域

**前缀算术（独立复算，`Verify.py` 断言）。** `t = 1176672733` 为素数；
`σ(19^276) = (19^277−1)/18 = 1109 · t · CB`，`v_t = v_1109 = 1`，
`CB` 为 **341 位合数**（15 个强伪素基全部通过为合数；无仓库因子分解，银行
key `"19 277"` 只存 `1109` 与 `t`，无 `CB` 基）。

**首域与余集。** 首枢轴活指数域为 **70 live / strict raw tail 188**；冻结 64/70
覆盖后余 `{1,2,8,16,18,28}`（`Nineteen/VerifyFirst18.py` 冷跑 exit 0，其输出明示
`First raw live 70 tail 188 remaining [1, 2, 8, 16, 18, 28]`）。已注册的**完整首**
`t^1`（`Pricing/Join276T1.md` + `Verify276T1.py`）与 `t^18`（`Nineteen/First18.md` +
`VerifyFirst18.py`，floor 2412）排除 1 与 18，故**当前剩余首指数 = 2, 8, 16, 28**。

**221 条注册条件（快照 SHA-256 `465f634266b0…e5105`，写入时间 23:45）。**
全部为 `Key=[19,276]`、`Status=VERIFIED_CONDITIONAL`、且都是**首层**排除
（Exact 最多 3 个坐标）。按首指数分布：`f=1:1, f=2:47, f=8:44, f=16:43, f=18:1,
f=28:85`。逐项重建（`Verify.py` 断言精确集合）：

| f | 已排除的 Euler 位置 | 已排除的 ordinary atom（精确集合） |
|---:|---|---|
| 2 | `1109`（T28Euler pivot 2） | `1109^e`, `e = 184,186,…,274`（46 个） |
| 8 | `1109` | `1109^e`, `e = 172,174,…,256`（43 个） |
| 16 | `1109` | `Q^1, Q^5, Q^6`（3 个）；`1109^e`, `e = 156,…,232`（39 个） |
| 28 | `1109`、`U` | `1109^e`, `e = 132,…,196`（33 个）；`U^12` 且 `1109^e`, `e = 24,…,108`（43 个）；`U^e`, `e∈{14,16,18,20,22,24,26}`（7 个） |

其中 `Q=90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529`
（104 位），`U=244980869729503357305949`（24 位）。核对：46+1+43+1+3+39+1+33+50+2 = 221。

**supersession。** 完整首 `t^1` / `t^18` 覆盖其全部后代：`Join276T1` 的 136/138 个
`1109` 子层、`Hard13`（`1109^2,13^276`）、`E18Upper`、`Even276` 的 f18 部分等均被
包含；这 221 条中没有任何 f=1/f=18 的后代行（最大 Exact 长度 3），因此不存在被
重复计入的“增量”。PR #11 撤回的最小提升 work 未被本目录使用。

**剩余域形态（非有限列表）。** 对每个 f，剩余是参数族：Euler 素数可取任意
`≡1 mod 4` 的外部素数（除已排除的 1109/U），ordinary 指数为未被上表排除的偶数
（并受 `X·D` 尺寸与已提交定价的进一步必要条件约束）。已提交文档给出更细的开放
子情形，例如 f=16 的 **Q², Q⁴**（`First16Q1` 只闭合 Q¹；Even276 闭合 Q⁵,Q⁶），
f=28 的 **U^12 + 1109^e (e=2,4,…,22)** 等。这些族均无提交的森林/因式分解数据。

## 2. D 的分解状态（银行 + 仓库数据）

对每个 f：`X = 19^276·t^f`，`Y = σ(19^276)·σ(t^f)`，`D = Y/gcd(Y,X)`；
`CB | D`（`gcd(CB, X)=1`），因此 `CB` 是四个余纤维共同的**匿名强制块**。

| f | `σ(t^f)` 块 | 块分解状态 | D 中可认证/已知部分 | D 中未分解部分 |
|---:|---|---|---|---:|
| 2 | `Φ_3(t)`（19 位） | **完全**：`3·3301·349471·400067671`（银行 key `t 3` 同值） | 22 位（1109 + 上述 4 素） | **341 位 = CB** |
| 8 | `Φ_3·Φ_9`（73 位） | **完全**：`3²·19·109·3301·349471·400067671·71045275663·1855697171563·3240339201835207864880400631`；最后 28 位因子无仓库证书 | 47 位 | **369 位 = CB · 28 位无证书因子** |
| 16 | `Φ_17(t)`（146 位） | `Q`(104) × `R`(42)；两者均 probable prime，无通用 ECPP 链（`Q` 有 `First16Q1` 包内证书；`R` 无） | 4 位（仅 1109） | **486 位 = CB·Q·R（Q,R 无通用证书）** |
| 28 | `Φ_29(t)`（254 位） | `U`(24) × **231 位合数**；`U` 有 `Pricing/VerifyT28U.py` 包内 Pocklington | 4 位（仅 1109） | **595 位 = CB·U·231 位合数** |

`VerifyT28U.py`（exit 0，132 s）与 `VerifyFirst16Q1.py`（exit 0）确认了 `U`、`Q` 的
包内素性及相应子层排除；但 `3.24e27`、`R`、`CB` 的因子与 `Φ_29/U` 的 231 位余因子
**在任何本地/远端 ref、银行或 ECPP 资产中都没有**。`CB` 的银行基查询（`"CB d"`）
全空；试除到 `10^5` 与有界 Pollard rho 未找到因子（非“无小因子”的证明）。

## 3. 森林下界（两种整数递推；均 < 10^2400）

只把**仓库内可认证**（<2^64 确定性 MR）的素因子作 roots，owners 由银行在
witness 处发现（精确整除校验；银行仅作发现）。`Compose.Forest.lower` 与
`PivotCheck.exact_leaf` 的整数结果相等：

| f | X 位 | D 位 | 强制 base `X·D` 位 | roots | owners | 下界 floor | 与 B 差距 | 闭合？ |
|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 2 | 372 | 363 | 734 | 5 | 225 | **1147** | 1253 位 | 否 |
| 8 | 426 | 416 | 841 | 8 | 238 | **1357** | 1043 位 | 否 |
| 16 | 499 | 490 | 988 | 1 | 28 | **1014** | 1386 位 | 否 |
| 28 | 607 | 598 | 1205 | 1 | 28 | **1232** | 1168 位 | 否 |

（f=16/28 的 roots 只有 1109，因为 Q/R/U/3.24e27 无通用仓库证书；把这些包内已证
素数也作 roots 的简单 cell 估计只会再增约 3×其位数，仍远低于 B，故不改变结论。）
**未封任何包**，未声称首纤维闭合。

## 4. 严格障碍图（逐纤维缺失项）

* **共同缺失（f=2,8,16,28）**：`CB = σ(19^276)/(1109·t)` 的因子分解。`CB` 是 341 位
  合数，仓库/银行/ECPP 均无；它是 D 的强制部分，缺少它就无法把该强制块展开为 roots。
* **f=2**：除 `CB` 外 D 已完全分解（`Φ_3` 全知）——**只差 `CB`**。这是四个余纤维中
  分解条件最好的一个。
* **f=8**：除 `CB` 外还差 `3240339201835207864880400631`（28 位）的素性证书（若未来
  能给出 Pocklington/ECPP 即可用；ECPP 目录无此链）。
* **f=16**：除 `CB` 外还差 `Q` 与 `R` 的通用证书（`Q` 可由 `First16Q1` 包内验证器
  重放；`R` 需新证书），以及 Q²/Q⁴ 分支自身的 `σ(Q^e)` 分解/森林数据（无提交）。
* **f=28**：除 `CB` 外还差 `Φ_29/U` 的 231 位合数分解、`U` 的通用证书（可由
  `VerifyT28U.py` 重放），以及 U^12 分支的森林数据。
* **发现数据缺口**：仓库内只有完整首 1/18 的森林包（roots/owners/ECPP）；四个余首
  没有提交的根/owner 树、也没有对应 `σ` 递推因式分解。银行的 bases 多为大素数且不在
  银行索引中，递归在浅层停止。因此森林下界停在 1014–1357。
* **不是一般性阻力**：`First18` 用 6 roots / 551 edges / 39 ECPP 在同一 `CB` 匿名
  强制块仍在 base 的情况下达到 floor 2412；说明只要发现数据到位，森林机制可以超过 B。
  本目录的障碍是“缺因式分解/缺证书/缺发现树”，不是“任何森林都到不了 B”。

## 5. 复现

```sh
# 冷验本目录全部断言（Windows/WSL 均可，无需银行；0.3 s）
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight19-276/Verify.py
# -> PASS 四纤维 floor<2400；221 条/complete firsts/排除集合精确；OBSTRUCTION MAP PASS

# 银行发现（WSL；仅发现，不是验收）
cd Research/AstraFinalAfternoon2400/Overnight19-276
python3 Recon.py && python3 Recon2.py && python3 Build276.py   # 需要 /home/storm/opn

# 既有验收器（确认当前余域与子层状态）
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Nineteen/VerifyFirst18.py       # exit 0, 70/live/remaining [1,2,8,16,18,28]
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Nineteen/VerifyEven276.py       # exit 0
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Nineteen/VerifyFirst16Q1.py     # exit 0 (Q^2,Q^4 剩余)
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Pricing/VerifyT28U.py           # exit 0, 132 s
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Pricing/VerifyT28Euler.py --pivot 28  # exit 0
```

## 6. 未证明 / 不声称

* 不关闭 `(19,276)`、不关闭任何分片、不新增已注册条件条目；本任务仅障碍图。
* 不声称任何余首纤维（2,8,16,28）或其子情形（f=16 Q²/Q⁴、f=28 U^12 等）被排除。
* `CB`、`R`、28 位 `Φ_9` 因子、`Φ_29/U` 的 231 位余因子的素性/分解均未证明；银行因子
  仅作发现用途，不进入任何素性结论。
* 行文中的 cell 估计（Q/U/R 作 roots 的增量）是带标签的启发式，不是下界声明。

## 7. 文件与摘要

| 文件 | 作用 | SHA-256 |
|---|---|---|
| `ledger_snapshot_Results.json` | 23:45 写入的只读账本快照（221 条来源） | `465f634266b09396ad751f23054fba6f5263348c990963a65928f27f201e5105` |
| `triage.json` | 前缀/D/块分解/森林叶/余域数据 | `bdf8f9fdd1e0d562050df5b1597a9ef5a7fc23c0980f006775470598ea24dc95` |
| `Verify.py` | 冷验证器（无银行；精确断言全部结论） | `31895e277dbf2854f98b5cb15d798239a699d6fb10270cc04a3382397a54cc20` |
| `verify_output.json` | 验证器输出摘要 | `28920b73383532c99781758621d9a9cd894a746804ee133f0f1304d4abe87f74` |
| `Build276.py`（WSL） | 银行发现 + 森林下界 + 余域 | `aab97850f208f4c9095644bf88cccf1bb0b18b94f1d675b9be6216b01a7db9c6` |
| `Recon.py` / `Recon2.py`（WSL） | 初始/深入侦察 | `28c028dc…` / `7e35ff24…` |
