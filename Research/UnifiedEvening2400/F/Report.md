# F — independent audit (baseline e9e164c)

## 审核结论与入口

| 结论 | 验收与限制 |
|---|---|
| **(19,276)完整键** | [完整审计](Full276.md)、[永久冷门禁](Full276Gate.py)、[冻结64案回执](Base276Replay.txt)、[新374叶全冷回执](Final276Replay.txt)。连同独立封闭的 (19,222)，真实研究前沿 **3033闭/39开/48键/31单键片/52关联**；其它按首层或局部分域的数字不再贡献这两个键的投影。 |
| **(19,222)完整键** | [独立复核、历史拼接与新投影](Full19.md)、[完整离线门禁](Full19.py)。五末端第三实现全部严格超界；只接纳该键投影到3032/40/49/32，不改变基线文件。 |
| 首层联合赋值 | [独立批量复算](Batch.md)、[脚本](BatchAudit.py)：扩展17键试验中87个完整偶首纤维通过；另[独立奇首复算](OddAudit.py)完成36个奇首（24+9+3），两类严格互斥，合计123个首纤维。与其他算法的条件、整键不能直接相加。 |
| (31,268), f=102, H=3 | [独立图与奇重数核验](ThreeHigh.md)；继承旧第三高=3归约，不能据此单独清空f=102。 |
| (31,268), f=102, H=4 | [四高条件的完整分层审阅](FourHigh.md)、[独立末图](FourHighAudit.py)。无3、3²、3高三种位置，末图内外账分离，不把不同角色同一份丰度重复排；新必要条件 H≥5，不是闭键。 |
| (31,268), H=5 且 v3=2 | [五高子域与终端检查](FiveHigh.md)：额外高底的实名/泛型分区，最终 160958 个标签均无返流，余丰度不足。H=5 本身仍开放。 |
| (19,276) 早期 f=8,16（历史中间态） | [五个嵌套叶的独立第三重算](Nested276.py)和旧 Q 子域拼接，此阶段曾余首 2,28。该历史片段现已被 [374叶整键验收](Full276.md)完整包含，**当前余域为空**。 |
| (3,856) E3, s=680..723 | [最新44层及见证等级](Root3Refinements.md)，区别独立全算、组合复验与未重算的全窗；不是整键。 |
| A/B/C/D/E 的其他研究 | [边界、独立回放与未声称结果](Additional.md)。不将余数格、同余柱、整族、完整首纤维和精确键相加。 |

## Baseline gates

All commands run in the repository root, Python 3.11, `-I -S -B`, no optimisation. Arithmetic involving decimal conversion additionally permits `-X int_max_str_digits=0`.

| Replayed gate | Result |
|---|---|
| `Sources/Python/RepositoryStructureChecks.py` | exit 0; 22,643 tracked files, tracked Markdown links resolve. Untracked additions are not checked. |
| `Sources/Python/FinalSprintLedgerChecks.py` | exit 0; 18 frozen packet hashes, historical 2990/82/92. |
| `Research/FinalNight2400/Project.py` | exit 0; 3029/43/53/35. |
| `Research/AstraFinalAfternoon2400/Verify.py ledger projection` | both children exit 0; 3031/41/50/33; exactly three historical full keys, 867 condition rows; (7,34) negative control touches two shards. |
| `Research/UnifiedEvening2400/F/Baseline.py` | 107 manifest commands, all direct programs/explicit packet paths exist. 870 ledger entries' proof, verifier, certificate, review paths exist. 19 Overnight entries refer to 7 verifiers none named directly by manifest. |

The repaired manifest pair `root31-two-joint-independent root31-x2-first400-independent` also passed: f=210 and 156, then f=400 (812.2s + 10.7s). `OvernightAudit/Audit11X16V2.py` completed 402 historical checks, with three previously recorded observations. Such arithmetic reproduction is distinguishable from soundness of the hypotheses (next section).

Do not promote a condition because its evidence exists, because another verifier with a similar name passed, or because shard projection passed. This audit is not a replay of all historical arithmetic. The manifest's no-argument runner is expressly limited to listed commands. The 19 Night entries are not directly invoked by that manifest; lack of direct invocation alone says nothing about indirect coverage. Aggregate numbers above count different snapshots, not additional closures.

## Independent replacement arithmetic: fixed key (11,16)

[PriceAudit.py](PriceAudit.py) is new, stdlib-only, does not import old scripts or trust their arithmetic. It independently proves the pivot prime with a complete Lucas witness; enumerates ordinary and Euler-square losses; cross-multiplies rational lower bounds; and checks the cofactor split. Run `python -I -S -B Research/UnifiedEvening2400/F/PriceAudit.py`.

Suppose `11^16 || N`, `t^f || N`, `t=σ(11^16)=50544702849929377`, `f=52,60`. Write `q^α || N` for the unique Euler factor. Both indicated fixed rows are ordinary, so `q` is external to them (but may divide their odd output). Set `G(x,h)=1+x+…+x^h`. For every non-Euler ordinary prime row `r^h`, use atom `(r,h)`; split the Euler row into `(q+1)G(q²,(α−1)/2)`. The latter is **geometric**, not the divisor sum of a prime-power with composite base. When `i=v_t(q+1)>0`, its second factor is `1+…+1=(α+1)/2 mod t`, nonzero. When `i=0`, the second factor may supply t: for example `61|σ(13^5)` despite `61∤14` and `6<61`. Price only `q^(α−1)` for that atom, leaving just a single `q` unpaid. Do not count `q^α` a second time. The supply demand is `d=f−1`: fixed 11-row supplies exactly one, t-row supplies none.

Each contributing atom `G(r,h)` has `h` even (Euler-square also), `r` prime or a square of one prime, and `h+1<t` by the size cap. If `r≡1 mod t` it contributes zero; otherwise `o=ord_t(r)>1` is odd and divides `h+1`, with `o|t−1`. LTE gives `j=v_t(r^o−1)`, no further contribution since `h+1<t`. Thus `j≤d≤59` for any actual component. `r^h≥r^(o−1)`; if a strict deficit relative to `t^(2j)` exists then `r<t^j`, so Hensel roots at depth j cover the entire size interval, without searching additional lifts beyond the canonical representative. Different atoms have distinct bases (one square atom at most, ordinary bases prime). Product of worst per-base losses therefore bounds the true correction. The enumeration admits all odd squares and base-2 Fermat pseudoprimes, over-inclusion only. It certifies the single pair `(121,17,1)`, gross loss `F=t²/121^16` (actual `q=11` is unavailable; retaining the overcharge is safe). Large-order shortcut first tests the size at **largest** d, then tests each actual valuation at modulus `t^j`, not `t^(j+1)` misindexed. Strict domain enumeration allows 3,5,…, that is, need not assume canonical-root bans providing a positive gain; excluding 7,19 is valid on the canonical root 11 branch.

For `i=0` the lower bound is `11^16 t^f ·5·t^(2d)/F`. For `i>0` it is `11^16 t^f ·(2t^i−1)^α ·t^(2(d−i))/F`, since `q+1` is even and divisible by odd `t^i`. Use exponent 1 or the least exponent 5 of the tail, each valid. No cofactor is multiplied into either price. Independently set `H=G(t,f)`, with `gcd(H,2·11t)=1` checked. Then `H|N`; if `q∤H`, `11^16 t^f H(2t^i−1)≤N`. If `q|H`, `c=H/q ≡ −H mod t^i` while `c≤floor(H/(2t^i−1))`. The code uses the **strict** residue gap, applying both tests for each i independently.

**Result:** for f=60 both α tails and all i are impossible. For f=52 only `α=1,12≤i≤38` survive these particular tests (27 i positions, not 27 keys). This result excludes no exact key by itself. The old 11×16 price verifier's `rlast<t` shortcut tests the wrong depth, and the old argument `v_t(σ(q^α))=v_t(q+1)` lacks a hypothesis. Its historical PASS is not evidence for these repairs; the replacement above treats both problems independently. No old certificates or ledger statuses have been modified.
