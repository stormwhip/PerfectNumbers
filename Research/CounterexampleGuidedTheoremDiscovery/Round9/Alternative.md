# Alternate singleton `(13,4)`: complete second cell `(150,42)`

For the canonical root `13`–exponent `4` scope (`19,7,11,31` absent, odd perfect `N≤10^2400`), the first pivot is `30941`. In the exact first fiber `v30941=150`, this packet excludes the **entire** second cell `v498301=42`. The [Round 3 predecessor](../Round3/Rare.md#L11-L23) left exactly `(v20427169357741,v9455489387)=(6,10),(12,10)` in that cell. Both are now proved impossible:

| New exact leaf | Strict base-10 bound floor | Roots / owner edges / ECPP subjects |
|---|---:|---:|
| `(6,10)` | 2401 | 1 / 162 / 27 |
| `(12,10)` | 2444 | 1 / 0 / 0 |

[First packet](AlternativeProoffortyTwoSix.json) uses a compact forest of unique certified owners obtained by expanding the weakest exact assignment. [Second packet](AlternativeProoffortyTwoTwelve.json) only needs `507211869799534351 | σ(9455489387^10)`; bounded local ECM suggested this label, and exact replay authenticates primality, forced occurrence and its minimum forest price. The larger factorization hints are not used as axioms. Neither packet assumes an Euler position or the primality or squarefreeness of a still-anonymous cofactor.

With both proofs, the local total increases from **18 to 19 of 27** complete second cells, leaving `{4,6,16,22,28,30,36,46}` under `f=150`. Whole-first coverage stays **74/122** (48 remain); singleton `P13_I00002` stays open. The `(7,24)` work is a different canonical key; this packet does not claim or reuse any of its exclusions.

## Independent replay

[Replay](AlternativeReplay.py) cold-checks the Round 3 predecessor and the archived second-fiber certificates, reconstructs each forced pivot and its exact finite domain, binds each packet to one unclosed predecessor leaf, and compares the Compose and independent absence-aware integer bounds strictly against `10^2400`. The optional `--scoped` only uses the frozen predecessor receipt and reconstructs the splits; it is not a substitute for the full archival cold run. A replay supplying only one of the two packet paths retains the other and does not close the second cell. Neither verification mode writes files.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round9/AlternativeReplay.py
```

[Discovery](AlternativeSearch.py) and [packing](AlternativePack.py) do not enter acceptance. A bounded direct run on the five exact, open first fibers `156,130,126,120,112` produced no closure (best diagnostic floors `1405,1171,1136,1741,1734`). The still-open `f150:h16` terminal `v18132126970886254222432971875539168655328508228949351=2, v6238738000693961756401718337214853=2` reached only floor 2323 in its initial bounded trial. These are discovery diagnostics, not strict exclusions or claims of realizability.
