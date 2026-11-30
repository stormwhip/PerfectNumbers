# Keys1930 进度日志（(19,30) 精确键）

**工作目录**：`Research/FlashOvernight2400/Keys1930/`。冻结基线 4793cb5a / E 组包只读。
所有素数 <2^64 确定性判定（`PrimeCheck.prime64`）；无 probable prime；无 ECPP 新链需要。
状态始终为 **(19,30) NON_CLOSED**；闭格=该完整反例前缀被严格排除，不等于键/片闭合。

## 时间线（2026-11-30 晚，本会话）

| 时间 | 事件 | 结果 |
|---|---|---|
| 21:31 | 读 BRIEF/Checkpoint/E 组 Report+Domain+Verify；确认 214 格结构 | 路线成立 |
| 21:35 | `Lib.py` 从 T 重建 214 格并与 E/Domain.json 逐格比对 | 完全一致（53/11/70/80） |
| 21:40 | `Scan.py`：每格 D 做 ≤10^7 完全试除 + Euler 分支平方补齐，E 式界复算 | 6 格闭（E4+2） |
| 21:45 | 发现 E 组 closure 的 Euler 折扣不必要：分支后取 min 可多留 1 mod 4 奇重素 | 18_106 越过 1 bit 缺口 |
| 21:50 | `ForestAll.py`：`Compose.Forest` 根= D 的已证素因子，无 owner 边 | 8 格闭（+1_98,18_101） |
| 21:53 | `GrowAll.py`：每格见证驱动增长（σ 残块试除 ≤10^6 → owner 子节点），4 轮 | **18/214 闭**（新增 14 格），196 余 |
| 22:00 | `Certify.py` 生成 `certs/closed.json`、`Residual.json`、`Coverage.json` | 18 闭全部 forest 单方法 >B |
| 22:03 | `Verify1930.py` 离线复验：214 格重建 + 18 闭格逐格整数界 + 196 余域 | PASS，exit 0，0.8 s |
| 22:08 | `Proof.md`、`Summary.json` 落盘 | 交付 |
| 22:10+ | `Target.py`：对最近 14 余格做结构分解（共享 C_12/C_18 + Phi_d(q_f) 分块）ECM 找新根 + 增长 | 进行中 |

## 关键数据

* 214 格：f=1:53、f=2:11、f=12:70、f=18:80；已闭 18（f=1:6, f=2:0, f=12:4, f=18:8）；余 196。
* 最近缺口（bit）：18_90 **1**、12_138/18_92 **19**、1_94 56、18_74 72、1_90/18_102 79、
  1_96 83、1_86 93、18_96 106；其后 145–7346。
* 闭格下界范围 7986–9362 bit（B=10^2400 为 7973 bit）。
* 增长典型增益：每格 +300–1500 bit；根/边节点全部 <2^64 确定性素。

## 方法要点（详见 Proof.md）

1. **Euler-位置分支平方补齐**：E 组“Euler 未定则丢弃最大 1 mod 4 奇重素、不用核素”改为分支后取 min：
   Euler=z 分支保留核素增益 K、Euler∈U 分支才丢 K；K 由 10^6 提到 10^7（+3.3 bit）。
2. **每格森林**：E 组只做纤维级森林（f=1 达 2949 bit，远低于 7973）；本组对每格以 D 的
   已证素因子为根、σ 残块素因子为 owner 边，冻结 `Compose.Forest` 递推给出严格整数下界。
3. **证书极简**：闭格只含 rows/D/base/roots/owners/head + 整数界；复验只依赖冻结
   `Compose`/`PrimeCheck`（stdlib），0.8 s 重放。

## 余域障碍（196 格）

* 每格 D 含约 2300–3900 bit 未分解余块（试除 10^7 后素因子均 >10^7）。
* f=12/18 分别共享未分解 C_12 (1514 bit)/C_18 (2276 bit)：找到其因子可一次改善 66/72 格，
  本轮 ECM 初探（18_90 得 38 bit、12_136 25 bit、12_138 24 bit 因子）尚不足以收口。
* f=1/2 小 h 格 base 仅 500–3400 bit，缺口数千 bit，需大量新因子/ECPP 大因子，现实不可达。
* 下一步：结构分块 ECM/ECPP 新根；共享 C_12/C_18 的更大因子；继续增长轮次。

## 复验

```powershell
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys1930/Verify1930.py
```
PASS 输出 214 格重建、18 闭格逐格 `Forest` 整数界 >10^2400、196 余域精确，exit 0。
加 `--history` 额外重放冻结 Night2400 包（19 个历史首值闭合，约 207 s）。
