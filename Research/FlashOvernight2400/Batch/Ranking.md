# Batch Ranking · 42 open exact keys (baseline 4793cb5a, 2026-11-30)

目标 `sigma(N)=2N`, N odd ⇒ N>10^2400（B 的 bit 长 = 7973）。本表排除 (7,12)（seven-twelve 专攻）。**计数单位随键不同层/分支，不可跨键或跨层相加**；每条都给出可直接引用的来源路径。

排序分 = 0.40·单键片 + 0.30·残域小 + 0.20·bit 缺口小 + 0.10·可复用记录数；b 缺口 = B_BITS − 文献残域代表下界的 bit 长（无文献下界时用本脚本重算的裸前缀 L0=p^e·sigma(p^e)，注明）。

|#|键|类|单键片/可清片|最新精确残域|文档 floor(10 进位)|缺口(bit)|缺口来源|复用记录|分|
|---:|---|---|---|---:|---:|---:|---|---:|---:|
|1|(31,2)|P|1|12 first-pivot live|2334|219.2|AstraFinalAfternoon2400/Overnight31Two|131|0.737|
|2|(19,30)|P/J|1|210 live cells|—|1|DualKey/E/Closure.json|0|0.689|
|3|(19,46)|P/J|1|45 open q^6 cells|2366|112.9|FlashOvernight2400/Batch/certs/cert46_|2|0.644|
|4|(3,856)|A|1|1 surviving (m,s) cell|—|5258|bare-prefix*|3|0.644|
|5|(3,12)|P/A|1|3 branches A/B/C|1809|1963.3|DualKey/G/Full.md|4|0.614|
|6|(11,16)|P|1|18 first-pivot live|—|7862|bare-prefix*|31|0.599|
|7|(11,4)|P|1|169 first-pivot live|—|7945|bare-prefix*|42|0.582|
|8|(11,18)|P|1|21 first-pivot live|—|7848|bare-prefix*|16|0.565|
|9|(31,268)|P/J/A|1|24716 projection cells|—|5317|bare-prefix*|77|0.563|
|10|(13,4)|P/L|1|94 first-pivot live|—|7943|bare-prefix*|28|0.562|
|11|(13,6)|P/L|1|35 first-pivot live|—|7928|bare-prefix*|15|0.552|
|12|(7,18)|P|1|13 first-pivot live|—|7871|bare-prefix*|1|0.547|
|13|(7,16)|P|1|47 first-pivot live|—|7882|bare-prefix*|1|0.519|
|14|(7,6)|L|1|228 direct second-level live|—|7939|bare-prefix*|0|0.494|
|15|(3,6)|P/A|1|4461 live cells (3 disjoint branches)|—|7953|bare-prefix*|11|0.491|
|16|(13,618)|A|1|A: s<=532|—|3399|bare-prefix*|3|0.432|
|17|(13,612)|A|1|A: s<=535|—|3443|bare-prefix*|3|0.432|
|18|(7,808)|A|1|A: linear s<=707|—|3436|bare-prefix*|2|0.430|
|19|(31,466)|A|1|A: s<=401, high Euler s<136|—|3355|bare-prefix*|0|0.426|
|20|(31,456)|A|1|A: s<=401, high Euler s<140|—|3454|bare-prefix*|0|0.426|
|21|(7,738)|A|1|A: linear s<=709|—|3829|bare-prefix*|0|0.425|
|22|(7,600)|A|1|A: Phi_601(7) single block|—|4603|bare-prefix*|0|0.423|
|23|(7,456)|A|1|A: s<=707-style supply constraints only|—|5412|bare-prefix*|0|0.422|
|24|(19,12)|L|1|supports|—|7870|bare-prefix*|0|0.420|
|25|(19,16)|L|1|L: single block|—|7836|bare-prefix*|0|0.420|
|26|(19,18)|L|1|supports|—|7819|bare-prefix*|0|0.420|
|27|(7,10)|L|1|L: A=1123*293459|—|7916|bare-prefix*|0|0.420|
|28|(13,2)|P/L|0(共片)|246 first-pivot live|—|7958|bare-prefix*|51|0.193|
|29|(11,48)|P|0(共片)|35 second-level cells|2022|1255.7|DualKey/B/Heads1148.json|9|0.163|
|30|(11,6)|P|0(共片)|77 first-pivot live|—|7931|bare-prefix*|21|0.151|
|31|(13,8)|P/L|0(共片)|76 first-pivot live|—|7913|bare-prefix*|13|0.135|
|32|(7,24)|L|0(共片)|40 direct second-level live|—|7838|bare-prefix*|0|0.120|
|33|(7,4)|L|0(共片)|225 direct second-level live|—|7950|bare-prefix*|0|0.094|
|34|(19,48)|L|0(共片)|supports|—|7565|bare-prefix*|0|0.020|
|35|(19,32)|L|0(共片)|supports|—|7701|bare-prefix*|0|0.020|
|36|(19,14)|L|0(共片)|L: eight historical supports (all contain 3,31|—|7853|bare-prefix*|0|0.020|
|37|(19,20)|L|0(共片)|supports|—|7803|bare-prefix*|0|0.020|
|38|(19,2)|L|0(共片)|L: complete support sieve only|—|7955|bare-prefix*|0|0.020|
|39|(19,4)|L|0(共片)|L: A=151*911|—|7938|bare-prefix*|0|0.020|
|40|(19,6)|L|0(共片)|L: A=701*70841|—|7921|bare-prefix*|0|0.020|
|41|(19,8)|L|0(共片)|L: A=3^2*127*523*29989|—|7904|bare-prefix*|0|0.020|
|42|(19,10)|L|0(共片)|L: single cyclotomic block|—|7887|bare-prefix*|0|0.020|

`*` = 无文献残域下界，缺口为裸前缀 p^e·sigma(p^e) 的 bit 差（严格整除，本脚本精确重算）。

## Top 5（动态排序）

1. **(31,2)** 分 0.737；残域 12 first-pivot live；缺口 219.2 bit；可清片 1；来源 `Research/AstraFinalAfternoon2400/Overnight31Two/REPORT.md`；复用 `Research/AstraFinalAfternoon2400/Overnight31Two/FastForest.py`
1. **(19,30)** 分 0.689；残域 210 live cells；缺口 1.0 bit；可清片 1；来源 `Research/DualKeyBreakthrough2400/E/Report.md`；复用 `Research/DualKeyBreakthrough2400/E/Verify.py`
1. **(19,46)** 分 0.644；残域 45 open q^6 cells；缺口 112.9 bit；可清片 1；来源 `Research/FlashOvernight2400/Batch/certs/cert46_q6_closed.json`；复用 `Research/DualKeyBreakthrough2400/F/Verify.py`
1. **(3,856)** 分 0.644；残域 1 surviving (m,s) cell；缺口 5258 bit；可清片 1；来源 `Research/UnitBalance2400/Inventory.md`；复用 `Research/AstraFinalAfternoon2400/Audit/Root3Native698Receipt.md`
1. **(3,12)** 分 0.614；残域 3 branches A/B/C；缺口 1963.3 bit；可清片 1；来源 `Research/DualKeyBreakthrough2400/G/Full.md`；复用 `Research/DualKeyBreakthrough2400/G/Verify.py`

## 计数与来源口径

- 单键片判定与共片键取自 `Research/DualKeyBreakthrough2400/OpenFrontier.json`（3037/3072 闭合、35 开放、43 键、28 单键片、46 关联）。
- 11/13 根首值余量：`Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md` 表；与 `ForestCoverage.json` 的 `remaining` 长度交叉登记。
- (11,48)：`Research/DualKeyBreakthrough2400/B/Partial1148.md` + `B/Heads1148.json`（v_t=12/16 余 15/20 次值）。
- (31,2)：`Research/AstraFinalAfternoon2400/Overnight31Two/ResidualTable.json`（12 首个残纤维；h=172 floor 2334）。
- (19,30)：`Research/DualKeyBreakthrough2400/E/Report.md`（214 精确活格、214−4=210 开放）。
- (19,46)：`Research/DualKeyBreakthrough2400/F/Report.md`（q^6 57/238 无条件余；q^10 1935/3834；q^12 222 层，分首值不可加）。
- (3,6)：`Research/DualKeyBreakthrough2400/B/36/Residuals.json`（804/2450/1207 三支独立，不可相加）。
- (3,12)：`Research/DualKeyBreakthrough2400/G/Full.md`（A/B/C 三支；B 支“尺寸/价格路线原理上不可闭合”）。
- L 类 19/7 低键：`Research/UnitBalance2400/Inventory.md` + `Research/UnifiedEvening2400/Matrix/Keys.md`（支持筛/条件证书，无统一精确余域计数，故计“unbounded/support-only”）。
- 匿名块键（7,456/600/738/808、31,456/466、13,612/618）：只有线性 s 上界与高次 Euler 条件，无有限精确余域。
