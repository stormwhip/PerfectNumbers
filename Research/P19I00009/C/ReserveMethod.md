# h48 anonymous emitter: disjoint compulsory blocks

Following the [Euler-position proof](Readme.md), [emitter-specific pricing](../D/Proof.md), and [first finite scan](FiniteMethod.md), this calculation starts from the **127** surviving exterior linear return pairs for the original `f18.h48` cell. It never credits any of the 23 already excluded pairs again.

Let `W=r^e` be the single ordinary input emitting the exterior Euler prime `q`. For an anonymous emitter, remove fixed and named-owner bases from the three blocks `Φ19(T)`, `Φ7(S)`, `Φ49(S)`. Their remaining factors respectively have decimal floors 685, 0 and 179. The middle block is 1. The checker proves that they are pairwise coprime and that their product equals the entire anonymous compulsory odd output. Since `W` is a power of one prime, it can share a prime with at most one block; `q` shares none, and all other primes are ordinary. The product of the other blocks must be paid separately, with one additional prime factor for each untouched nonsquare block. Exact division by every odd integer below 10001 certifies the lower bound 10001 for each such odd-valuation prime. Not identifying those primes or factoring the two large blocks does not weaken the validity. The minimum reserve over which block might overlap has decimal floor **183** (179 with no parity supplement). Named emitters are handled separately with exactly the previous per-owner test, not with this anonymous reserve.

For each exact `M` (Euler return) and `H` (emitter return), the reduced input budget `U` gives `qW≤U` while `qH<3W/2`. Independently, the ordinary joint price with the emitter's booked refund erased gives `N>raw⋅2q²/(3M²H)`. Thus each anonymous input row yields two simultaneous ceilings for `q²`; enumerating the allowed divisors `H` of `Y/M` maximizes the safe ceiling. We also keep the old window, the solo cost, and exact multiplier congruences. With no parity supplement there are 31 pairs left; with parity there are **30**, and 26 of their surviving windows become strictly shorter. No named emitter survives. These **97** exclusions are verified on the named 127-pair input, not added to diagnostics or overlapping counts.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior48Reserve.py --check
```

The optional `--cold-input` uses C++/GMP (WSL on Windows) and independently regenerates the priced and finite predecessor before comparing the full [reserve receipt](Exterior48ReserveReceipt.json). Without that flag the checker takes those existing independently checked packets as inputs. No whole-cell closure is asserted.

## Emitter confinement across all surviving windows

[EmitterBlock48.py](EmitterBlock48.py) verifies `2(XD/Zsmall)q0² ≥ 3B` in all 30 reserve windows. An emitter exterior to the large block would have its entire input outside `XD/Zsmall` (named emitters were already excluded), so `N ≥ (XD/Zsmall)qW > 2(XD/Zsmall)q²/3`, a contradiction. Thus the emitter base belongs to the 686-digit peeled `Φ19(T)` block. It is `1 mod 38`, because 19 does not divide the block and its exact order for T is 19. This conditional strengthening does not remove a coordinate by itself.

## Medium-width full scan

A [separate 23-tile full scan](Exterior48ReserveFinite22M.json) of the four original reserve windows with width in `(2,000,000, 22,000,000]` closes exactly `(7,24),(7,26),(8,18),(10,1)`. The scan covers 21,422,796 odd multipliers and 46,965 Fermat passes in the confined emitter check, with zero emitter or unresolved outputs. These four windows are disjoint from both the 16 shortest original reserve windows and the two separately scanned cyclotomic-shortened windows below. Thus this C packet's set union leaves **8** of the 30 reserve coordinates, before independently computed results on other coordinates. Replay the full inclusive tiling with `Exterior48ReserveFinite.py --min-width 2000001 --max-width 22000000 --compare Research/P19I00009/C/Exterior48ReserveFinite22M.json`.

## Finite scan after reserve

[Exterior48ReserveFinite.py](Exterior48ReserveFinite.py) rebuilds those 30 windows and scans the 16 of width at most 2,000,000 with the existing [GMP kernel](Exterior48Windows.cpp). All 605,180 odd multipliers in the selected windows are covered; 73,710 pass the small-factor/valuation/exterior filters, 1,338 pass Fermat, and every Fermat pass fails the kernel's confined emitter search. No unresolved generator or unconfined candidate is counted as closed. The [exact receipt](Exterior48ReserveFiniteReceipt.json) leaves **14** pairs. This is disjoint from both the earlier 23 whole-window exclusions and the new 97 reserve exclusions.

```text
python3 -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior48ReserveFinite.py --compare Research/P19I00009/C/Exterior48ReserveFiniteReceipt.json
```

## Stronger parity via the cyclotomic residue class

The peeled 685-digit-floor and 179-digit-floor nonsquares are divisors of `Φ19(T)` and `Φ49(S)` respectively. The checker verifies that neither corresponding index prime divides the peeled factor. A prime dividing either factor therefore has exact cyclotomic order 19 or 49, so it is 1 modulo 38 or 98 respectively. Searching only these residue classes certifies that the least odd-valuation prime of each block exceeds `10^8`. Testing composite integers in the classes can only weaken the certified minimum. [The exact projection](Exterior48CycloReserveReceipt.json) retains all 14 pairs from the preceding finite scan but tightens 11 of their windows, e.g. `(6,34)` from width 55,609,694 to 4,322,616 and `(9,9)` from 102,150,908 to 7,940,328.

```text
python3 -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior48CycloReserve.py --compare Research/P19I00009/C/Exterior48CycloReserveReceipt.json
```

The [tiled finite checker](Exterior48CycloFinite.py) fully closes `(6,34)` and `(9,9)` using the `10^8` parity endpoints. Across seven tiles, it covers 6,131,474 odd multipliers and 13,296 Fermat passes, with zero emitter candidates or unresolved order paths, leaving **12** pairs before other independent finite batches. The [receipt](Exterior48CycloFiniteReceipt.json) records every tile and both aggregate counts.

```text
python3 -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior48CycloFinite.py 6:34 9:9 --compare Research/P19I00009/C/Exterior48CycloFiniteReceipt.json
```

The same complete progression scan with [GMP](Exterior48Parity.cpp) raises both least odd-valuation prime bounds to `10000000001`; it leaves the 14 pairs but tightens 12 windows relative to the original post-finite reserve. In particular `(5,42),(6,34),(8,17),(9,9)` now have widths 2,084,294; 432,260; 11,532,886; and 2,391,802. [Exact endpoints](Exterior48Cyclo10BReceipt.json).

```text
python3 -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior48CycloReserve.py --gmp-bound 10000000001 --compare Research/P19I00009/C/Exterior48Cyclo10BReceipt.json
```
