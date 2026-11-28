# (11,18) 全分解首纤维：银行挖掘与闭合尝试（no-go 记录）

**任务**：用本地 checkfacts 银行（`OvernightEvidenceAudit/bank/`）对 `(11,18)` 的六个
**D 已完全分解**的首纤维 `F=1,2,4,10,22,28` 重建精确状态、计算最好的严格森林下界，
若能严格 `>10^2400` 就封包。**结论：六个纤维均未闭合**；本目录给出全部可机器复验的
下界与嵌套分裂记录，不声称 `(11,18)` 键或任何分片闭合。

**English abstract.** For the six residual first fibers of `(11,18)` whose compulsory
residue `D` is completely factored by the local bank dump, we reconstruct the exact
`Compose.State`, build the rooted forest with the full `D` factorization and
bank-discovered owners, and evaluate both integer recurrences
(`Compose.Forest.lower` and the independent `PivotCheck.exact_leaf`). The best
fiber-wide strict lower bounds are floors **515, 1154, 1298, 1942, 1772, 1992**
for `F = 1,2,4,10,22,28` respectively — all **strictly below** `10^2400`, so no
packet is sealed. Nested splits on the largest compulsory root close most
admissible exponent children (many with floors 2400–4435) but leave at least one
child below `B` in every split tried; the obstruction is the unfactored large
cofactor of `Φ_d(z)` / `(z+1)/2` for the remaining children. No key closure is
claimed.

## 1. 精确状态

对每个 `F`：`rows = [(11,18), (t,F)]`，其中 `t = σ(11^18) = 6115909044841454629`
（仓库冻结事实 `Coverage.FACTORS[(11,18)] = ((t,1),)`，本目录 `Verify21.py` 重新
断言 `t == (11^19−1)/10`）。`Compose.State` 断言无冲突、`X·D ≤ B`；`D` 完全分解，
`roots` 即 `D` 的全部素因子并带精确重数，`∏ roots^{v} == D`（验证器逐项复算）。

## 2. 直接森林下界（银行 owner 挖掘，两种递推）

银行协议：key `<base> <d>`（`d=a+1`，且银行只存**素数 d**），值为 `Φ_d(base)` 的素因子；
挖掘过程只把经**精确整除**验证且**有素数证书**（`<2^64` 确定性 MR，或仓库内
`NightOrder/ECPP` 链重放）的素数作为 owner。

| F | D 位数 | X 位数 | roots | owners | Forest 下界 floor | exact_leaf floor | 结论 |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | 19 | 38 | 4 | 221 | 515 | 515 | `< B` |
| 2 | 38 | 57 | 5 | 313 | 1154 | 1154 | `< B` |
| 4 | 76 | 94 | 6 | 294 | 1298 | 1298 | `< B` |
| 10 | 187 | 207 | 4 | 130 | 1942 | 1942 | `< B` |
| 22 | 414 | 433 | 3 | 380 | 1772 | 1772 | `< B` |
| 28 | 527 | 543 | 3 | 155 | 1992 | 1992 | `< B` |

两种独立递推的整数结果相等；`floor = floor(log10(bound))`。**这些叶子覆盖整个纤维**，
因此上表是已证明的纤维级严格下界（不是部分子域）。数据见 `bounds_iter.json`。

## 3. 嵌套分裂尝试（只在最大根上分裂）

对合法指数 `f = v_z(N)`（框架约束 `s.possible(z,f,c)`；`c = v_z(D)`）：
若 `X·z^f > B` 则子情形因大小被平凡排除；否则建立子状态
`rows + (z,f)`，用已知部分因子作 roots（父 `D` 因子 + 银行因子 + 试除）、
再次用银行挖掘 owners，要求 `min(Forest, exact_leaf) > B`。

| F | 分裂根 z 位数 | c | f0（首个 `X·z^f>B`） | 合法子情形 | 已闭合子情形 | 未闭合 f | 子情形最好 floor |
|---:|---:|---:|---:|---:|---:|---|---:|
| 22 | 409 | 1 | 5 | 3 | f=4 平凡 | 1,2 | 2271 |
| 28 | 512 | 1 | 4 | 2 | — | 1 | 1757 |
| 10 | 129 | 1 | 18 | 5 | f=10..17 平凡 | 4 | 2183（f=6） |
| 10 | 33 | 1 | 67 | 40 | 36 个（f≥9，floor 2523–4435） | 1,2,4,6 | 2393（f=1） |
| 10 | 25 | 1 | 91 | 45 | 42 个（f≥4，floor 2425–4341） | 1,6,10 | 2440（f=12） |

完整叶数据在 `split_candidates.json`，每个子叶的 roots/owners/head/floor 与
`closed` 标志均由 `Verify21.py` 逐项复验。最接近的是 `F=10`、`z(33位)` 的
`f=1` 子情形：floor **2393**，只差 7 个十进制位。

## 4. 未闭合的精确原因

* `F=10, z(33位)`：未闭合子情形 `f=1,2,4,6` 的强制剩余 `D'` 含 `(z+1)/2`（33 位）、
  `Φ_3(z)`（66 位）、`Φ_5(z)`（132 位）、`Φ_7(z)`（198 位）中尚未分解的部分。
  银行只覆盖其中少量素因子；剩余复合数没有可用的仓库内分解，故这些子叶下界停在
  1942–2393。
* `F=22`（`z` 409 位）：`f=1` 需 `(z+1)/2`（409 位）分解，`f=2` 需 `Φ_3(z)`
  （818 位）分解；`f=2` 子叶已到 2271 但仍差 129 位。
* `F=28`（`z` 512 位）：`f=1` 需 `(z+1)/2` 分解；子叶 1757。
* `F=1,2,4`：D 的根都较小，缺少大素因子分裂带来的位数；需要更深的自持 owner 树。
* 所有使用的 bank 因子都只作发现用途；进入下界的每个大素数都带仓库内 ECPP 链
  （验证器按 `sha256(str(z))[:24].json.gz` 重放至 `<2^64`），`<2^64` 的用确定性 MR。
  README_bank 中 4 个缺 ECPP 链的银行因子来自 `F=52` 等，不在这六个纤维里，未被使用。

## 5. 复现

```sh
# 复验全部下界与分裂记录（Windows 或 WSL，无需银行；仓库冻结数据）
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight11-18b/Verify21.py
# -> 6 direct leaves < 10^2400; all recorded split trials reproduce; no fiber closed
```

`Verify21.py` 冷跑 exit 0（约 12 s），断言：`t = σ(11^18)`；六个状态无冲突、
`X·D ≤ B`；`D = ∏ roots^{v}`（完全分解）；每个叶 `validate_forest` 通过、
`Forest.lower` 与 `exact_leaf` 精确相等且与记录 floor 一致；所有记录的合法 `f`
被穷尽覆盖（平凡大小排除或子叶 >B）；未声称任何纤维闭合。

## 6. 未证明 / 不声称

* 不证明 `(11,18)` 键闭合，也不声称任何分片闭合或前沿变化。
* 上表 floor 只是**已建立**的严格下界；未闭合子情形仍可能被更大分裂/更深的
  森林覆盖，但本目录未提供该证明。
* 银行因子是发现性数据；本目录没有把银行因子当作可接受素数，全部经证书重放或
  确定性 MR 校验。
