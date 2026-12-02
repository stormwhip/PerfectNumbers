# Exact `f16.h196` and `f16.h192` cells in `(19,46)`

Each receipt separately excludes an odd perfect integer `N ≤ 10^2400` with the four exact components `19^46`, `Q46^10`, `4098026841288271^16`, and `23^h`, where `Q46=(19^47−1)/18` and `h` is 196 or 192. There are no added bans or Euler assumptions. Neither closure uses the other new receipt. The result closes neither the entire `f16` row nor the `(19,46)` key.

The [replay](Replay.py) recalculates the fixed valuations, sigma deficit, size bounds, blocks, and all possible return depths. The nonlinear and exterior linear tests must both pass. Remaining internal Euler divisors are accounted for by exact progression enumeration and certified windows. The authenticated h212/h210, h208, h204, and h198 witnesses are mathematical interval evidence only: at matching block, modulus and residue, their actual index overlaps are credited; cold replay verifies each used witness at its original endpoints and clips any found factors to the true overlap. Reuse does not assume the neighboring cells themselves closed. All fresh windows belong to the same 1,899-bit residual `Φ11(Q46)/94254617349630233`. Cold replay uses only the standard library; [discovery](Discover.py) uses FLINT, a dyadic split of divisor magnitudes, and exact checking of the resulting polynomial rows.

| Exact height | Nonlinear roots | Linear wide calls | h212 bands | h210 bands / direct | h208 / h204 / h198 bands | Fresh gaps | Fresh tiles | Width cap (bits) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 196 | 1,143 | 81 | 698 | 174 / 7 | 18 / 17 / 28 | 22 | 31 | 383 |
| 192 | 1,145 | 82 | 682 | 174 / 7 | 18 / 17 / 28 | 31 | 97 | 401 |

Both replays also take 389,122 direct probes. The [h196 archive](H196.json.gz) has 128,569 bytes (SHA-256 `db40f88baa39ea661aaed6e563321feabbb8903e8bf2d9924c6df41ab0d0a66c`); largest attempted lattice dimension and scaled matrix entry are 12 and 11,775 bits. The [h192 archive](H192.json.gz) has 505,363 bytes (SHA-256 `a1a2423ab663e2911fa2e9ddbeb77d37da1456968df1f31e367604994dea3380`); corresponding maxima are 16 and 16,319 bits. Each replay regenerates and pins its full ordered gap coordinates, separately available in [h196](Gaps196.json) and [h192](Gaps192.json).

## Historical overlap and boundary

The [earlier inventory](../Neighbor204/Readme.md) starts from 102 frozen Dec02 `f16` heights, removing seven historical V22 closures plus independent `h208`, `h204`, `h198` proofs. The two heights here are distinct from those and reduce that **scoped** remainder from 92 to 90. This is not a claim about unexamined publications. Reusing h198 reduces fresh gaps **34→22** for h196 and **43→31** for h192; it leaves the largest gaps at 383 and 401 index-width bits respectively. One may regenerate the comparison without running FLINT.

`h190` is not closed. The first nonempty linear exterior Euler window appears at exact depth 110. Its raw progression contains seven terms `(2+4i)·23^110−1` for `0≤i≤6`; this records the emptiness-test obstruction, **not** that those terms survive exact-depth filtering, primality, or all Euler constraints. The younger internal lattice receipts do not by themselves resolve that exterior window.

```text
python -I -S -B Research/CHGN2400/Neighbor196/Replay.py 196
python -I -S -B Research/CHGN2400/Neighbor196/Replay.py 192
python -I -S -B Research/CHGN2400/Neighbor196/Test.py
python -I -S -B Research/CHGN2400/Neighbor196/Compare.py
```
