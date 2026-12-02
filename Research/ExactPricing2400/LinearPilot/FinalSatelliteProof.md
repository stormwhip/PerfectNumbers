# Corrected strict exterior cutoff at `10^546`

The same proof and frozen factor hints described below give **`q<10^546`** after raising the proved ordinary mass bound to `10^132`. The 16-satellite DFS reaches 5,425,716 exact nodes, with largest free prime 210,071 and at most fourteen simultaneous owners. C remains empty in its original-floor supplier census. Eleven A windows close without odd fallback: 66,141,831 primary pairs in total, a maximum of 42,768,831 in `(269,11,1)`, and zero survivors after residue filtering. The standard-library replay took 554 seconds. LF SHA-256 of the [corrected `10^546` receipt](Budget132Q546SatelliteCorrected.json): `86e49d731d4f621dc6c16b2db38027e14bfface4a85b3a4f069241429543e5bb`.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/SatelliteCutoff.py --budget 132 --exponent 546 --hints Research/ExactPricing2400/LinearPilot/DeepSatelliteFactors.json --hints Research/ExactPricing2400/LinearPilot/FinalSatelliteFactors.json --compare Research/ExactPricing2400/LinearPilot/Budget132Q546SatelliteCorrected.json
```

## Exact `10^546` arithmetic census

| A key `(ℓ,c,a)` | Primary CRT pairs | Survivors after residue filters |
| --- | ---: | ---: |
| `(269,7,1)` | 26,099 | 0 |
| `(269,11,1)` | 42,768,831 | 0 |
| `(269,15,1)` | 1,942,026 | 0 |
| `(269,19,1)` | 713,771 | 0 |
| `(269,21,1)` | 251 | 0 |
| `(269,23,2)` | 20,528,443 | 0 |
| `(269,25,1)` | 1,145 | 0 |
| `(269,27,1)` | 19 | 0 |
| `(269,27,2)` | 105,496 | 0 |
| `(269,28,1)` | 45 | 0 |
| `(269,29,1)` | 55,705 | 0 |
| **Total** | **66,141,831** | **0** |

The [A-only receipt](Budget75Q572.json) is used only to certify the independently scanned floor `R_A=7.9·10^12` (1,013,173,907 prime divisions), **not** its withdrawn endpoint. The [uniform both-block receipt](Budget75Q573Both.json) supplies `R_C=5·10^12` (1,697,759,404 prime divisions in C and 646,176,364 in A). The [roughness audit](RoughCutoff.md) explains the scope correction. For A, the frozen one-floor census uses `R=R_A` for support and model mass `K_A=floor(K R_C/R_A)` throughout the census, refinements, and supplier gates: the compulsory opposite-block payment is then bounded conservatively by `K_A R_A≤K R_C`. The ordinary-mass DFS and historical-floor C census use the true `K`, not the model mass.

## Faster reference cutoff at `10^550`

For the canonical `(31,268),3229^102` fiber under `N≤10^2400`, **`q<10^550`**. This improves the [corrected `10^559` proof](DeepSatelliteProof.md) without a new roughness scan or billion-pair join. It still does not establish an axis or root-key exclusion.

As before, the verifier uses two separately pinned historical roughness checks: `R_A=7.9·10^12` for A support, and `R_C=5·10^12` for the independent C parity lift in A-supplier budget calculations. In the frozen uniform-R routine it explicitly uses `K_A=floor(K·R_C/R_A)` with `R=R_A`; refinements and optional supplier gates use the same compensated input. The historical C supplier census itself is empty without raising `10^11+1`. The widened mass cutoff is `U=4,999,999,999,999` plus sixteen exact ordinary satellite bases throughout. The [additional hints](FinalSatelliteFactors.json) are verified prime, below `Q`, exact divisors of the named sigma outputs, and disjoint from A and C; the [previous hint file](DeepSatelliteFactors.json) and its exact large-prime proofs are unchanged. Pending obligations accumulate valuations, with each selected even input power paid once.

The exact contradiction to mass at most `10^128` uses 2,172,500 nodes; maximal selected free prime 165,133; maximal selected owner count fourteen. Seven A bins close: `(269,11,1)`, `(269,15,1)`, `(269,19,1)`, `(269,25,1)`, `(269,27,1)`, `(269,27,2)`, `(269,29,1)`. No odd refinement or analytic supplier gate is needed. Minimum-cost exact CRT directions process 1,799,872 primary pairs total; largest bin 838,054; no survivors after residue filtering. Replay took 190 seconds. LF SHA-256 of the [corrected receipt](Budget128Q550SatelliteCorrected.json): `b3fc736b9d10624dfc17ca6ca483079bb320f14d72b9f69b62776ef373026e25`.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/SatelliteCutoff.py --budget 128 --exponent 550 --hints Research/ExactPricing2400/LinearPilot/DeepSatelliteFactors.json --hints Research/ExactPricing2400/LinearPilot/FinalSatelliteFactors.json --compare Research/ExactPricing2400/LinearPilot/Budget128Q550SatelliteCorrected.json
```
