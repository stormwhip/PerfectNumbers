# Corrected strict exterior cutoff at `10^550`

For the canonical `(31,268),3229^102` fiber under `N≤10^2400`, **`q<10^550`**. This improves the [corrected `10^559` proof](DeepSatelliteProof.md) without a new roughness scan or billion-pair join. It still does not establish an axis or root-key exclusion.

As before, the verifier uses two separately pinned historical roughness checks: `R_A=7.9·10^12` for A support, and `R_C=5·10^12` for the independent C parity lift in A-supplier budget calculations. In the frozen uniform-R routine it explicitly uses `K_A=floor(K·R_C/R_A)` with `R=R_A`; refinements and optional supplier gates use the same compensated input. The historical C supplier census itself is empty without raising `10^11+1`. The widened mass cutoff is `U=4,999,999,999,999` plus sixteen exact ordinary satellite bases throughout. The [additional hints](FinalSatelliteFactors.json) are verified prime, below `Q`, exact divisors of the named sigma outputs, and disjoint from A and C; the [previous hint file](DeepSatelliteFactors.json) and its exact large-prime proofs are unchanged. Pending obligations accumulate valuations, with each selected even input power paid once.

The exact contradiction to mass at most `10^128` uses 2,172,500 nodes; maximal selected free prime 165,133; maximal selected owner count fourteen. Seven A bins close: `(269,11,1)`, `(269,15,1)`, `(269,19,1)`, `(269,25,1)`, `(269,27,1)`, `(269,27,2)`, `(269,29,1)`. No odd refinement or analytic supplier gate is needed. Minimum-cost exact CRT directions process 1,799,872 primary pairs total; largest bin 838,054; no survivors after residue filtering. Replay took 190 seconds. LF SHA-256 of the [corrected receipt](Budget128Q550SatelliteCorrected.json): `b3fc736b9d10624dfc17ca6ca483079bb320f14d72b9f69b62776ef373026e25`.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/SatelliteCutoff.py --budget 128 --exponent 550 --hints Research/ExactPricing2400/LinearPilot/DeepSatelliteFactors.json --hints Research/ExactPricing2400/LinearPilot/FinalSatelliteFactors.json --compare Research/ExactPricing2400/LinearPilot/Budget128Q550SatelliteCorrected.json
```
