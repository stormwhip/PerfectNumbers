# Selected-owner profile audit toward `10^542`

The [isolated mass verifier](OwnerProfile142.py) uses the published K136 setup plus exact divisors from [named free-owner profiles](OwnerProfile142.json). The legacy verifier and all previous receipt files are unchanged. It checks each new factor for primality, exact divisibility of the selected source's sigma, and disjointness from both rough blocks. Each new base lies below the Euler threshold, and is charged only when forced or selected; 5·10^12 remains the conservative both-block roughness floor.

The existing 23-satellite setup at K144/Q542 halted at node 1,533,208 on `{3:36,13097927:4,5:2,37:18,89:18,1297:6}`. Five added exact divisors force this named profile above `10^222`. At K142/Q542, the augmented setup next halted at node 991,931 on `{3:40,83:12,1249:10,5:2,59:2,3541:4,137:10,541:6}`. Nine exact divisors of four selected rows force its mass above `10^264`. The third K142 frontier arrived at node 1,902,440 on `{3:100,5:2,59:12,67:18,149:6,1657:4}`. Three newly checked exact divisors force its input mass above `10^196`. With all three named profiles included, the full exact mass DFS completes: ordinary mass >`10^142` for `q≥10^542`, under the canonical fixed-fiber assumptions. The [mass receipt](Budget142Q542Mass.json) records 26 satellites, 2,085,927 exact nodes, maximum free prime 89,909, maximum simultaneous owner count 15, and 25,329 distinct-tail prunes. Its normalized LF SHA-256 is `5d46b6ab66b532e2f35e81f953b00429fc1003891d8cbfd87098f12fa729678b`.

A corrected Q542 census at K142 prospectively has nine A bins and an empty historical-floor C census. The largest projected bin is 6,272,615 pairs with the [prime-square filter](PowerCutoff544.md); the next is 2,551,705. At true mass `3·10^141`, the c11 projection is 57,024,268; at K141 it jumps to 427,348,342. Thus K142 is a sufficient target; K144 is unnecessary for a bounded Q542 replay. No new whole join has been executed for this study.

```sh
python -I -S -B Research/ExactPricing2400/LinearPilot/OwnerProfile142.py --profiles-only
python -I -S -B Research/ExactPricing2400/LinearPilot/OwnerProfile142.py
```
