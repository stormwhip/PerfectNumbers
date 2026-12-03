# Three exact f4 exclusions from the certified Φ5 parity split

The [standard-library replay](Replay.py) excludes an odd perfect `N≤10^2400` with exact components `19^46`, `Q46^10`, `4098026841288271^4`, and `23^h` for each `h=270,268,266` separately, where `Q46=(19^47−1)/18`. Each seed and its disjoint blocks are reconstructed independently; no other height is assumed closed.

| Exact h | Lifted nonlinear roots | Wide calls | Direct probes | Old h212 bands / h210 direct bands | Raw exterior before → after |
|---:|---:|---:|---:|---:|---:|
| 270 | 1,228 | 20 | 27 | 58 / 1 | 333167154438878342495707557534963512 → 0 |
| 268 | 1,228 | 23 | 26 | 70 / 2 | 2607843676333246606672862474450747275025 → 0 |
| 266 | 1,228 | 25 | 27 | 82 / 2 | 197857945270727825383649365546388431664467033 → 0 |

The replay checks the same fully factored Φ5 tail established in the [f4.h276 proof](../AlternateMore/Readme.md), including exact factor multiplication and the Pocklington test for the largest prime. It checks that the tail occurs in exactly one actual block per seed and replaces, rather than stacks on top of, the previous completion premium for that support. All internal progressions are resolved by direct probes and the authenticated [h212/h210 interval archives](../../ProofTreeV22/Lattice210.py); no later f16 archive or fresh lattice work is used. Applying the same price to h262 and h258 still leaves 85,563,639,181,082,934,348 and 1,392,700,721,078,947,460,476,443 raw exterior terms respectively. Those heights are not claimed.

## Requested f10.h232 and f12.h212 alternative

At exact f10.h232 the current price leaves 9,039,798,193,832 raw linear exterior terms. Holding all other verified bounds fixed, the smallest integer additional multiplier guaranteed to empty every exterior progression is **4,630,515,732,361,381**, set by depth 150. The most accessible factor target is the 507-bit tail of `Φ11(4098026841288271)/11`; the other large tail has 1,041 bits. Neither previously proved f12.h214 nor f4.h276 factorization applies to those two tail products. At exact f12.h212 the corresponding threshold is **270,109,940,643,084,875,695,986,697**, depth 130, with a 306-bit target. Bounded ECM (16 curves, B1 10,000, B2 100,000) did not split either target; this is not a lower bound on its least factor. Neither cell is claimed.

The scoped f4 count is **124** after these three new exclusions: 143 frozen minus 15 historical V22 minus four alternate proofs (including h276). The scoped f12 count stays 103. Neither row nor parent is closed.

```text
python -I -S -B Research/CHGN2400/AlternateParity/Replay.py 270 268 266
```
