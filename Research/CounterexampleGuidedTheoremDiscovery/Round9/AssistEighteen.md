# Assisted `(7,24):f=18`: three new whole second fibres

Scope: odd perfect `N≤10^2400`, `7^24∥N`, `19∤N`, `v_31280679788951(N)=18`. The exact forced second pivot is `P=1459180622460730357595416187071631`; `g=v_P(N)`. The directly compatible domain is `{2,4,6,8,10,12,14,16,20,22,24,26,28}`, with strict naked tail at `g≥58`.

| Newly excluded whole `g` | Packet | Cold receipt | Strict decimal floor | ECPP subjects |
|---:|---|---|---:|---:|
| 2 | [packet](AssistEighteenTwoPacket.json) | [receipt](AssistEighteenTwoReceipt.json) | 2402 | 220 |
| 4 | [packet](AssistEighteenMaskPacket.json) | [receipt](AssistEighteenMaskReceipt.json) | 2402 | 199 |
| 22 | [packet](AssistEighteenNearPacket.json) | [receipt](AssistEighteenNearReceipt.json) | 2400 (strict) | 216 |

The three portable standard packets passed an isolated [generic replay](../Round7/AutoAbsence.py) in 6.53 s total. Each leaf has equal integer bounds from Compose and MaskedForest, strictly above the exact `10^2400` cap. No child is counted from a hint alone. The `g=4` leaf is direct: it independently authenticates `3∤N` from `5|σ(P^4)` and the `7^24·3²·5` abundancy obstruction. It therefore covers the entire conditional second fibre, including both formerly open nested exponents and the one formerly closed nested exponent. The older `[4,6]` nested leaf is not a separate whole-second tally.

Combining with earlier [Round4](../Round4/CompulsoryF18.json) and [Round5](../Round5/FocusedF18.json) packets yields 9 of 13 complete second fibres `{2,4,8,14,20,22,24,26,28}` and exactly `{6,10,12,16}` open locally. `g=8` was already complete. **No full first, key, or shard is claimed for this work.**

[Assisted search](AssistEighteenSearch.py) uses the generic absence derivation on each exact prefix, existing owner edges, factor-bank hints and bounded witness-driven growth; [packing](AssistEighteenPack.py) verifies new ECPP and strips unused labels. For `g=22` the earlier R6 hint was 2242, the initial focused search reached 2367, and a preserving resume crossed the exact cap in 14.637 s. Initial assisted hints on the four open cells `6,10,12,16` reached `1467,1553,1939,2093`; one bounded preserving pass each then reached `1547,1604,2077,2238`, all nonstrict. These are discovery bounds, not exclusions. No deeper sampled child is counted.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery'
python -I -S -B "$d/Round7/AutoAbsence.py" "$d/Round9/AssistEighteenTwoPacket.json" "$d/Round9/AssistEighteenMaskPacket.json" "$d/Round9/AssistEighteenNearPacket.json"
```
