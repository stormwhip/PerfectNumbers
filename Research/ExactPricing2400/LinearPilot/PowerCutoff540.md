# Strict exterior cutoff `q<10^540` with primary CRT moduli 49 and 121

For the canonical `(31,268),3229^102` fiber with `N≤10^2400`, **`q<10^540`**. All nine A bins close and the original-floor C census is empty. The [exact receipt](Budget144Q540Power.json) records 15,983,364 primary pairs (7,849,168 in c7 and 6,274,326 in c11) and zero full-filter survivors. Normalized LF SHA-256: `2e6430d7acb1404c9d5e05400c20262ea4a514eb9bca1a59b5d07a504c73b649`. Cold standard-library replay took 270.4 seconds. This is not an axis or root-key exclusion.

The [Q540 verifier](PowerCutoff540.py) reruns the exact ordinary-mass bound `M>10^144` for `q≥10^540`, with the same 26 certified satellites and three named profiles as the [K142 audit](OwnerProfile142.md). The [K144 mass receipt](Budget144Q540Mass.json) records 2,730,394 nodes, largest selected free prime 118,691, at most 15 simultaneous selected owners, and 31,242 prunes from the distinct-free-owner envelope. The verifier matches the complete receipt with normalized LF SHA-256 `8989fddb0b51c0d74b01c813acbe6490e4f1069835ad612dec612ee5dcb44448` before launching any whole join.

It checks both cyclotomic identities, prime indices, block oddness and absence of index ramification. It uses the pinned [A-only roughness](Budget75Q572.json) for A support and [both-block roughness](Budget75Q573Both.json) for C's parity increment via `K_A=floor(K R_C/R_A)`; the A-only cutoff itself is not used. The historical C census is checked separately, and a nonempty odd fallback is refused.

In the c7 and c11 rows the primary CRT includes the prime-power moduli 49 and 121 respectively. For `A=r^c y`, `c=p∈{7,11}`, the verifier checks that `p` is odd prime and `p∤A`. It computes the `c`-th-power image in the cyclic group of units modulo `p²` of order `p(p−1)`. It requires `gcd(c,p(p−1))=p` and checks the same `p−1` admissible `y` residues by independent direct enumeration of `A/r^c` over all units. The mod-49 residues are exactly `6,10,16,33,39,43`. Nonunits, a wrong paired exponent, and a composite base are rejected by explicit controls. Each selected modulus must occur in exactly one primary CRT group, and oversized or unresolved joins fail closed.

```sh
python -I -S -B Research/ExactPricing2400/LinearPilot/PowerCutoff540.py --self-test
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/PowerCutoff540.py --compare Research/ExactPricing2400/LinearPilot/Budget144Q540Power.json
```
