# Fractional extension of the exact `10^546` cutoff

**Strict cutoff: `q<2.4·10^545`.** The [completed receipt](Budget132Q24e544Fractional.json) records 96,573,298 newly checked primary pairs in 12 gaps, zero full-filter survivors, and a largest gap of 71,324,139 primary pairs. Its normalized LF SHA-256 is `34e4aac92e20fc6c5216c226be9ef92fcb3358698863c9686367feededd63767`. The fractional replay took 627 seconds, excluding the prerequisite `10^546` replay.

The [fractional verifier](Fractional546.py) tests the threshold `24·10^544 = 2.4·10^545` at the same `10^132` ordinary-mass budget. Its inherited intervals are conditional on successful replay of the [exact `10^546` proof](FinalSatelliteProof.md). The digest pins the precise prior arithmetic; it is not a proof of that arithmetic by itself. The extension **does not** inherit the prior mass bound below its original threshold: it redoes the exact abundance and ordinary-mass DFS at the new threshold, using the same 16 certified satellites.

The original-floor C census is empty. In the A census, `R_A=7.9·10^12` prices A support, and `K_A=floor(K R_C/R_A)` with `R_C=5·10^12` conservatively prices the opposite C parity payment. These two roughness claims are pinned to the [A-only roughness scan](Budget75Q572.json) and the [both-block scan](Budget75Q573Both.json), respectively. Neither an old A-only Euler cutoff nor a new roughness scan is used.

For every inherited row the verifier independently reconstructs the old census and checks the block/order key, cofactor power, precise inclusive endpoints, and exact exclusion. For each new row the intersection with the corresponding old interval is covered by replay; a new key gets no inherited coverage. The remainder is split into disjoint inclusive intervals and checked for total coverage. There are 12 current keys and 12 new gaps. Each new gap has a 100-million-pair resource gate; an unresolved interval is never an exclusion. The verifier does not claim a coordinate, axis, or root-key closure.

To replay in order (standard library only):

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/SatelliteCutoff.py --budget 132 --exponent 546 --hints Research/ExactPricing2400/LinearPilot/DeepSatelliteFactors.json --hints Research/ExactPricing2400/LinearPilot/FinalSatelliteFactors.json --compare Research/ExactPricing2400/LinearPilot/Budget132Q546SatelliteCorrected.json
python -I -S -B Research/ExactPricing2400/LinearPilot/Fractional546.py --self-test
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Fractional546.py --compare Research/ExactPricing2400/LinearPilot/Budget132Q24e544Fractional.json
```
