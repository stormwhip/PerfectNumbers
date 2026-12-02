# Complete disjoint band from 3·10^25 to 4·10^25

For precisely the [small exterior zero-return emitter origin subcase](Proof.md), **`q<3·10^25`**. The new certificate covers `3·10^25≤q<4·10^25`; the [published upper band](Band40.md) covers the adjoining endpoint and above. No whole origin is closed by these statements.

Let `Q=3·10^25`. By the [cofactor proof](Cofactor.md), the length `ℓ=h+1` must be prime, and length 3 is impossible. With `m=σ(r^h)/q` and `r≤R_h=min(10^8,floor((W/Q)^(1/h)))`, monotonicity gives `m≤floor(Φ_ℓ(R_h)/Q)`. The [cofactor census](Band30Count.py) checks every integer in this bound, including possible multiplicities: the ramified ℓ is allowed at most once, while any allowed prime `1 mod 2ℓ` could repeat. The maximum bound is 13, and the only nonunit possibilities are `(h,m)=(4,5),(12,13)`. The latter has no odd base `r≡1 mod 13` in the exact output and joint-size windows. The complete replay still enumerates that empty class.

| Cofactor | Odd size- and residue-feasible bases | Scoped rows | Composite by witness | Large satellite | Smooth small satellites |
|---:|---:|---:|---:|---:|---:|
| 1 | 87,699 | 5,604 | 5,130 | 460 | 14 |
| 5 | 26,097 | 1,549 | 1,380 | 166 | 3 |
| 13 | 0 | 0 | 0 | 0 | 0 |
| Total | 113,796 | 7,153 | 6,510 | 626 | 17 |

The [cold verifier](Band30.py) reconstructs the scoped rows and checks every remaining strong-test pass against the [exact ledger](Band30Ledger.json), SHA-256 `288720bbed833bdbdcffc013381d0e0fe4433371113f549753f06eed8ad906a0` after LF normalization. Strong-test passes are not counted as proved primes. One disjoint exterior prime from `(q+1)/2` suffices in 626 cases. In the other 17, smooth cases, the full small leave-one-out premium is dropped, then the factored Euler output yields exact net lower costs for its distinct forced ordinary owners, with negative premiums allowed as refunds. No separately forced cofactor owner is charged again.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band30.py
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band30Count.py
```
