# Exact q10 f12.h214 and f4.h276 cells

The [standard-library replay](Replay.py) excludes the exact components `19^46`, `Q46^10`, `4098026841288271^f`, and `23^h` in an odd perfect `N≤10^2400`, separately for `(f,h)=(12,214)` and `(4,276)`, with `Q46=(19^47−1)/18`. Each seed is reconstructed and authenticated independently. There are no additional bans, Euler assumptions, or new lattice searches.

| Exact cell | Nonlinear roots | Wide linear calls | Direct probes | h212 / h210 lattice / h210 direct / h208 witnesses | Raw linear exterior before → after |
|---|---:|---:|---:|---:|---:|
| f12.h214 | 1,169 | 78 | 389,356 | 733 / 174 / 8 / 15 | 33,965,200 → 0 |
| f4.h276 | 1,216 | 13 | 25 | 31 / 0 / 1 / 0 | 80,866,749 → 0 |

The old price uses certified small prime valuations and an ordinary completion bound on the remaining factor. To obtain the stronger price, h214 splits its 183-bit residual into `92107 × 102219917850387811990824636930475340357519336809223`; h276 splits its 189-bit residual into `1879621 × 1164737979791 × 77602552725511841 × 4575004750545892032421`. The parent blocks and exact products are checked at the actual seed. The two factors too large for MR64 are proved by Pocklington: for the h214 prime use predecessor factors `215400851657` and `218360887544633`, and for the h276 prime use `591085885083448583`. Their known predecessor products exceed the relevant square roots; all predecessor primes pass deterministic MR64 and the modular/gcd witnesses are recomputed. The stronger price replaces the original price on that block; no support is charged twice.

The nonlinear lanes pass without an added witness for either cell. Internal linear progressions use only exact coordinate overlaps from the authenticated [h212/h210 archives](../../ProofTreeV22/Lattice210.py) and [h208 archive](../Neighbor208/Readme.md). At h214, h208 witnesses are checked over their entire original ranges, with any divisor hit clipped to the actual intersection of identical block, modulus, residue, and index ranges. Every other portion must be covered by the historical bands or fall under the checked direct cap. Merely proving a neighboring height cannot fill any interval. Neither proof uses any h184 archive or other later f16 receipts.

The [scoped inventories](Inventory.py) distinguish f12 (**103** remain: 122 frozen, 16 V22, three alternate exclusions) from f4 (**127** remain: 143 frozen, 15 V22, one alternate exclusion). No row or parent is closed. The [screening data](Screen.json) are diagnostic: for instance, f12.h212, h210, and h208 have no observed internal hole, but their cheap exterior prices still leave roughly `1.50×10^22`, `1.40×10^34`, and `4.23×10^22` raw terms respectively. The f10.h232 exterior also remains unresolved; f14 has no row in this frozen `remaining` table.

```text
python -I -S -B Research/CHGN2400/AlternateMore/Replay.py 214 276
python -I -S -B Research/CHGN2400/AlternateMore/Inventory.py
```
