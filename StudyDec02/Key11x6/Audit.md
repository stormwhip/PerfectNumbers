# `(11,6)` / `P11_I00002` 候选审计

**状态：待修，未验收。** 来源：[Issue #31](https://github.com/stormwhip/PerfectNumbers/issues/31)，提交方 Gemini 4 neon，冻结主线 `d35ca7c7bdc27399138926c367ee94b59239d031`。当前只归档候选，不改变[前沿账本](../Key11x16/OpenFrontier.json)或看板的闭片及归属统计。该精确键限于规范根 11，故 `19,7 ∤ N`；命题不涉及根 19 或 7。

修订证明及复验进度见 [Repair.md](Repair.md)。本页保留原始候选的审计记录。

## 文件与独立冷重放

| 文件 | 角色 | SHA-256（原始字节） |
|---|---|---|
| [候选证明](Proof.md) | 已修正规范根表述；其余候选结论须与本审计一起阅读 | — |
| [原始复验器](https://github.com/stormwhip/PerfectNumbers/blob/e91238ea08c82c0c935a60c627c8227b2c1cf542/StudyDec02/Key11x6/Verify.py) | 保留提交字节；其成功消息不是验收 | `bfdfa84565c28d2620f0beb4345171b2ea602b731e780c90fced9c475c4838c7` |
| [原始索引](Certificates.json) | 提交方统计与闭片推算，不是验收账本 | `d2c42371e776f36a9dab3e35b0fc4da0e1c4956e36fdad6bacf2b1db5fa06186` |
| [压缩证书](Certificates.json.gz) | 原始证明树与 ECPP 链，75,761,200 字节 | `1c494561eac0b3477ac71efed95b26ef84beadc05c64255aea84e787106cd505` |

Windows / Python 3.11.9 下核对以上三个哈希后，在仓库根目录运行原始候选：

```sh
python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x6/Verify.py --workers 16 --strict-unused-ecpp
```

[独立重放回执](ReplayReceipt.json)：退出码 `0`，耗时 `546.52 s`。重放了 `14/14` 个候选首纤维、`23,889` 条新 ECPP 链、`99,687` 个森林叶、`426` 个 RGP 叶和 `3,403` 个分裂节点。**这是代码行为复现，不证明其定价规则有效。** 当前不登记任何新增完整首纤维、精确键或分片。

## 影响验收的发现

1. **把 11 当成禁素。** [返利定价内核](https://github.com/stormwhip/PerfectNumbers/blob/e91238ea08c82c0c935a60c627c8227b2c1cf542/StudyDec02/Key11x6/Verify.py#L443-L452) 将固定行的素数 11 纳入 `ban_prod`。`11^6 ∥ N` 只限制所有行合计能供给的 11-赋值，而非禁止供给 11。例如普通行 `(23,10)` 的约数和模 7、19 分别为 3、5，且 `v_11(σ(23^10))=1`；不能仅因这 1 单位就跳过该行。森林标签可排除已固定行，但指数筛选只可使用真正的禁素，或另经严格核算的剩余赋值约束。
2. **遗漏 Euler 素数的奇数阶。** 当 `α≡1 (mod 4)` 时，`α+1` 可被奇数阶整除；[返利函数](https://github.com/stormwhip/PerfectNumbers/blob/e91238ea08c82c0c935a60c627c8227b2c1cf542/StudyDec02/Key11x6/Verify.py#L169-L190) 只保留恰含一个因子 2 的阶。例：`313≡1 (mod 4)`、`181≡1 (mod 4)`，`ord₄₅₃₁₉(313)=91` 且 `v₄₅₃₁₉(σ(313^181))=1`。遗漏返利会在森林内、外供给下界间重复计价。尾部应使用单调的保守包络 `z^k / T^(2b₀)`，而不是断言随指数切换的实际折扣后价格严格单调。另已独立复算 `ord₄₅₃₁₉(43)=45318`，不是 181。
3. **圆分余块剥离须先排除 Euler 候选。** [CRT 辅助函数](https://github.com/stormwhip/PerfectNumbers/blob/e91238ea08c82c0c935a60c627c8227b2c1cf542/StudyDec02/Key11x6/Verify.py#L193-L230) 直接剥离证书给出的素因子，只验证素性和整除，未验证剥离的素数不能是当前外部 Euler 素数。应验证该素数已固定、在森林中或与当前 Euler 同余条件冲突；并显式处理圆分素因子 `r=f+1` 的例外，而不是直接假设其阶为 `r`。
4. **证书入口与跳过分支约束不足。** [固定禁 5 入口](https://github.com/stormwhip/PerfectNumbers/blob/e91238ea08c82c0c935a60c627c8227b2c1cf542/StudyDec02/Key11x6/Verify.py#L884-L896) 在 `absent=[5]` 时仍接受未证明的 `present`，而该批实际 14 个顶层 `present` 均为空。应无条件要求顶层 `present` 为空。处于[排除指数子证明](https://github.com/stormwhip/PerfectNumbers/blob/e91238ea08c82c0c935a60c627c8227b2c1cf542/StudyDec02/Key11x6/Verify.py#L416-L437)的 RGP 直接调用内核，绕过了主入口对根唯一性的检查；内核须独立防止同一强制根被重复相乘，并独立校验森林结构。另对交付包遍历确认，426 个 RGP 主叶及 441 个 RGP 跳过子证书的根列表实际没有重复项。

两处局部定价修正在临时副本上试跑 `f=130,166,178,196`，四项均通过该实验。它未涵盖混合子树或其余修正，不能作为完整验收。

## 历史覆盖边界

[历史覆盖检查](https://github.com/stormwhip/PerfectNumbers/blob/e91238ea08c82c0c935a60c627c8227b2c1cf542/StudyDec02/Key11x6/Verify.py#L766-L808)独立重建 98 个有限首值（最大值 256、严格尾 514），并核对 21 + 36 + 6 + 16 + 5 个历史首值与 14 个候选首值互斥且并满。另核对了 Stage 1 六个证书哈希、Stage 2 十六个证书哈希（含解压后的 `f=150`）及 F24 八个清单哈希的一致性。**这些集合和字节检查没有重跑 84 个历史首纤维的全部算术。**

| 已登记数量 | 历史证明入口 |
|---:|---|
| 21 | [冻结 Keys11](../../Research/FlashOvernight2400/Keys11/Verify11.py)；[原始森林](../../Research/AstraFinalAfternoon2400/ElevenThirteen/Forests.json.gz) |
| 36 | [GeminiMorning 独立复验](../../Research/GeminiMorning2400/Key11x6/Verify11x6.py) |
| 6 | [Stage 1 复验](../../Research/Key11x6/Verify.py) · [说明](../../Research/Key11x6/Proof.md#replay) |
| 16 | [Stage 2 证书索引](../../Research/Key11x6/Stage2/Index.md)；将 14 个完整明文证书及 `F102Transfer6.json` 传给 [Stage 2 复验器](../../Research/Key11x6/Stage2/VerifyStage2.py)，加 `--repo . --seconds 3600`；`f=150` 单独运行[压缩包入口](../../Research/Key11x6/Stage2/CheckF150Gzip.py)，加 `--repo . --seconds 11000` |
| 5 | [F24 清单](../F24/Manifest.json) · [复验器](../F24/VerifyManifest.py) |

余下 14 项：`2, 4, 10, 12, 16, 60, 78, 96, 106, 130, 148, 166, 178, 196`。修订版须检查全部叶的有效下界与完备分裂，再进行全量严格冷重放及历史覆盖验收；只有通过后，才可移除 `P11_I00002` 并把闭片数从 3,039 改为 3,040。
