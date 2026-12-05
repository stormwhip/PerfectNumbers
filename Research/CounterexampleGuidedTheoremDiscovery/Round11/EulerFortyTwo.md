# Assisted exact f2:g1:h42 closure

Scope only `(7,24):f2:g1:h42`, `N<=10^2400`, and `19 ∤ N`. Existing exact outer pivot `18041773231`, within height 42 the forced pivot is `87184830590537963263`; exact compatible exponents are all even `2..36`, tail 74. The [Round10 packet](../Round10/TwoEulerNestedPacket.json) previously proved all except fourth exponents 4 and 6. This is assisted computation, not an autonomous key-closing run.

- **`k=4`:** ECM split the exact compulsory 247-bit remainder into the prime labels `102770077909490809259461` and `1574896161452606700280986385007756026430140270822201` in 13.93 s. The larger root gives a five-height exact axis, but no split was needed. Changed-factor direct forest reached strict floor 2455 in 4.14 s (prior 2127).
- **`k=6`:** Initial compulsory ECM missed 1365- and 382-bit components (34 s cap each). Changed minimizing-witness factor hints and direct growth crossed the strict integer margin in 63.48 s (prior floor 2150, new floor 2400). Optional stronger compulsory factoring was stopped once the strict candidate existed.

The [Round11 packet](EulerFortyTwoPacket.json) and [receipt](EulerFortyTwoReceipt.json) cold-verify both new leaves with equal integer bounds strictly exceeding `10^2400`, displayed floor 2400 each. It uses 487 ECPP chains (37 freshly generated); pack plus replay 58.64 s. SHA-256 `bc0917a4623a8d3f001f4038074ff4880e6dd61fc500dc1899f2fb0eda4f5ec7`. The matching-axis [standalone cold union](EulerFortyTwoUnionReceipt.json) rechecked both packets in 311.227 s and covers all of h42, not any other h or the whole g1.

[Producer](EulerFortyTwo.py) can profile compulsory and actual-witness components, grow or refine a conditional exact forest, and cold-pack the verified leaves. Discovery trails: [k4 profile](EulerFortyTwo4Profile.json), [k6 profile](EulerFortyTwo6Profile.json), [k4 forest](EulerFortyTwo4Direct.json), [k6 forest](EulerFortyTwo6Direct.json). Proof replay does not need these hints.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round11/EulerFortyTwoJoin.py
```
