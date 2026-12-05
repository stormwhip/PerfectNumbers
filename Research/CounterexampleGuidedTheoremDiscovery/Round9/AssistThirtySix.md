# Assisted canonical `(7,24)` first `f=36`

Scope: odd perfect `N <= 10^2400`, exact `v_7(N)=24`, `19 ∤ N`, and exact `v_31280679788951(N)=36`. The forced second prime is `74567947633`; its exact domain has 46 exponents and the strict bare tail starts at 130. The [joined receipt](AssistThirtySixJoinReceipt.json) reports `new_complete:[36]` and `open_paths:[]`.

| Evidence | New second exponents relative to rows above |
|---|---|
| Frozen [Round4 packet](../Round4/CompulsoryF36.json) | 10 leaves |
| Frozen [Round5 return cut](../Round5/ReturnThirtySix.py) | `{5,9,13,21,25,33,37}` after deduplication |
| Assisted [Round6 upper packet](../Round6/F36Upper.json) / [receipt](../Round6/F36UpperReceipt.json) | `{34,36,38,40,42,44,46,48,50,52,56,58}` |
| [Direct packet](AssistThirtySixDirect.json) / [receipt](AssistThirtySixDirectReceipt.json) | `{4,8,14,20,22,24,26,28,30,32}` |
| [Lower packet](AssistThirtySixLower.json) / [receipt](AssistThirtySixLowerReceipt.json) | `{1,2,6,12,16}`; floors 2401, 2407, 2401, 2407, 2402 |
| [Final packet](AssistThirtySixFinal.json) / [receipt](AssistThirtySixFinalReceipt.json) | `{10,18}`; floors 2402, 2409 |

Search preserved the eligible already-grown forests and applied bounded ECM to actual minimizing-witness residuals. Recorded stages (including per-component hint labels, prior floors, and input/checkpoint hashes) are in the [provenance manifest](AssistThirtySixStages.json). The final obstruction was `g=10`: floor 2113 after first enrich, 2386 after the second stage, then 2402 after 14 prime hints from 12 targeted components. A broader exact third split had 14/19 strict discovery children (weak `{2,4,6,12,16}`); this incomplete split is not used. At `g=2` the proved local 5-absence raised the same incumbent 2348→2355, before unmasked direct search reached 2407; this exploratory mask is not used in the delivered proof.

Cold replay from the repository root:

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round9/AssistThirtySixJoin.py
```

The [cold join](AssistThirtySixJoin.py) recomputes the return proof and independently verifies each frozen/new forest packet with the strict Compose/MaskedForest equality test, then matches exact pivots/domains/tails before union. This is **assisted**, not autonomous CGTD, and claims no full key or shard.
