# h78 analytic price graft: five exact owner heights remain

The [35-prefix parent](H78Graft.md) is unchanged. [PriceGraft78.py](PriceGraft78.py) pins its SHA-256, replaces only the numbered literal open leaves in the [receipt](Packets/H78PriceGraft.json), and replays the entire resulting owner/native cover. Indices are zero-based in lexicographically sorted exact-prefix order. Each replacement uses the exact two large receivers and authenticates every named prime dividing the branch's actual unmet output. No discovery result, native rerun, or inferred valuation is used to close a leaf.

**30 of 35 prefixes excluded; h78 still OPEN.** The exact complement is `v_854308671269(N) ∈ {2,4,6,8,10}`, within the original h78 seed. All `v=12` subcases and all prior odd top-owner heights `1,5,9` are excluded. Replay counts: 33 splits, 88 price leaves (58 old, 30 new), 32 odd-completion leaves, 61 replayed complete native subtrees (1,570 underlying terminal leaves), and five open leaves. None of this closes a whole second cell.

[Emitter78.py](Emitter78.py) also recomputes an analytic transfer diagnostic. In all 35 prefixes the anonymous part of exact unmet demand separates into 2–9 pairwise coprime peeled cyclotomic blocks, including `Φ13(T)` and `Φ79(130027)` with floors 433 and 396 respectively. A compulsory anonymous emitter belongs to exactly one such block. A genuinely exterior emitter belongs to none; the diagnostic budgets it separately. Among solved prefixes with no fixed Euler row, the exterior Euler size/price screen already gives zero possible return coordinates; the direct price also excludes single Euler placement among named and nonlinear alternatives. The other five prefixes exhausted the per-prefix 16-second analytic trial, so neither single-block confinement nor a strict bound `r<H` has been established there. Block-reserve profiling is diagnostic, not needed by the price receipt.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/PriceGraft78.py Research/P19I00009/B/Packets/H78PriceGraft.json
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Emitter78.py
```
