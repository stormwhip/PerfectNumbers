# Checkpoint · ClaudeOpus2400

- 冻结基线：`de6657884532c77cde119251c34ca29d59b497d6`（`origin/main`，含 PR #22 合并 `8849a983`）。
- 分支：`research/claude-opus-2400-20261130`；新证据仅写入 `Research/ClaudeOpus2400/`，未修改任何冻结文件。
- 开放 PR：启动时 0 个，无重复子域。

## 最终成果与状态

1. **`(11, 48)` — `PROVED_FULL_KEY`**：修复 PR #22 的 6 项一致性检查，闭合最后三格 `(12:4)`（2538 位）、`(12:6)`（2473 位）、`(12:2)`（精确丰度证 $5 \nmid N$ + 2404 位），独立重放全部 19/19 首值。全局账本更新为 **3037/3072 闭合、35 开放片、42 键（-1）、29 单键片（+1）、45 边（-1）**（[OpenFrontier.json](OpenFrontier.json)）。
2. **`(7, 12)` — `VERIFIED_CONDITIONAL`**：闭合首个父前缀 `12,2,66`（59 → 58 父）及 4 个精确格（308 → 304 格，[Residual3.json](Key712/Residual3.json)）。
3. **`(31, 268)` — `VERIFIED_CONDITIONAL`**：给出精确仿射盒算法完备证明并独立重放 1/11（120,368 窗，余 `19/2/1`）与 1/10（123,205 窗，0 未决，余 `15/1/1`），将 1/10 层提升出 `CANDIDATE`；单轴与原点（$q > 1000$ 统一截断收紧至 $\alpha \ge 53$）同步复验（[Summary31268.json](Key31268/Summary31268.json)）。
4. **可迁移理论 — `PROVED_GENERAL_LEMMA`**：共享子树证书引理在 `(7, 12)` 五个父前缀实测 +816..+819 位；有限圆分阶与源容量联合界给出精确二歧、最小反例并在 `(3, 856)`、`(31, 268)`、`(13, 618)` 三键对照验证（[TheoryResults.json](Theory/TheoryResults.json)）。

## 统一复验命令

```
python -I -S -B -X int_max_str_digits=0 Research/ClaudeOpus2400/Verify.py
```
