# Targeted partial first fiber `(13,4):166`

Under `N ≤ 10^2400` with canonical root 13, the exact row `30941^166` forces three independently certified prime factors of `σ(30941^166)`, each occurring once in that output:

| Prime | Checked by |
|---|---|
| `2065517791` | Deterministic 64-bit primality test |
| `17524520117257100848430454128587` (`A`) | Embedded ECPP |
| `1401893420449242755720400276112069` (`Z`) | Embedded ECPP |

The remaining 672-digit quotient is left unfactored in the proof. It is **not** used as a prime or assigned an exact valuation. A modest discovery pass on the alternative f162 found a tentative 10-child candidate, not certified here; the f156 pass found no candidate factors, not evidence of primality. The f166 split is narrower: exact `v_A` has just `{2,6,8,10,12}`, with bare tail 30. One power of `A` is already included in `D`.

The [packet](Split166.json) verifies **17 zero-edge forests**, with base-10 floors 2409–3007, without using donor labels. The [checker](Check.py) regenerates exact domains, independently agrees on each bound, and checks eight embedded ECPP subjects. On the main axis, the exact values `{2,8,10,12}` close. The exact residual is four cells, all under `v_A=6`:

| `v_Z` | Next forced prime | Open exact exponents |
|---:|---:|---|
| 1 | `33549059558432987` | `{4,6}` |
| 2 | `4172622425263009186106182733041711389110509850711870432006207161` | `{1,2}` |

In the bounded factor-only discovery, their size floors were 2290, 2219, 2102, and 2195 respectively; these do not rule out the cells. A strict abundance guard did not close any of them. No first fiber, key, or shard is closed by this certificate. The [first receipt](Receipt.json) pins this intermediate recursive residual. A [separate exact forest](ResidualA6Z1K4/Check.py) closes `(A6,Z1,K4)` with 8 roots, 32 owners, and strict floor 2403. The composed residual therefore consists of three cells: `(A6,Z1,K6)` and `(A6,Z2,L1/L2)`. [Probe.py](Probe.py) is discovery-only.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/NextEven/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/NextEven/Tests.py -v
```
