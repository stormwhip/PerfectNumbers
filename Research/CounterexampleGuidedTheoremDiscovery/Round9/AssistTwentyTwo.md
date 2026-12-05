# Assisted exact closure work for root7 f22

Scope: `(7,24)`, `N<=10^2400`, `19 ∤ N`, `v_31280679788951(N)=22`. The Round3–6 cold union left exactly `g=1,h=2` and `g=1,h=10,k=2`. The computations here were manually directed; they are not an autonomous CGTD run.

- **h10:k2:** Exact 166-bit compulsory remainder `63708685121484929427981186659674755038093166953347` factored by GMP-ECM in 0.269 s as `68635889685867331453 × 928212417921101820752963321599` (independent PARI corroboration). The larger factor is an exact forced pivot, with domain `{4,6,10,12,16}` and strict bare tail 34. The five discovery floors were `2565,2695,2931,4108,3278` in 33.60 s combined. Cold leaf floors `2422,2440,2438,2455,2413` verify **the entire h10:k2 path**.
- **h2:** The forced prime `51143514483669949109443992985483` has exact fourth domain `{4,6,10,12,16,18,22}`, tail 46. The main packet certifies fourth heights `{10,12,16,18,22}`, cold floors `2406,2406,2416,2402,2415`. The initially weak heights 4 and 6 (floors 2195/2243) were investigated separately.
- **h2:k6:** A bounded ECM run on its 627-bit compulsory residual found `900174930809154142292053`; the exact domain is `{2,4,6,8,10,12,14,16,18,20,22}`, tail 46. Initial screening produced ten strict hints. Only nested height 2 was left at 2339, resumed to 2384, then rose to 2430 after bounded witness ECM and adding exact-divisibility links.
- **h2:k4:** Stronger 45.83 s and 53.40 s ECM probes of the 370-bit compulsory residual found no factor. The direct branch improved to 2266. A change of target to seven actual minimizing-witness residuals found 10 candidate prime factors; seeding the revised bank and reevaluating the graph reached strict floor 2448 in 20.65 s.

The first [packet](AssistTwentyTwoPacket.json) / [receipt](AssistTwentyTwoReceipt.json) cold-verify 10 leaves with 462 exact used ECPP chains (43 newly generated); 304.95 s total packing and replay. SHA-256 `934504960157ff21be5f1e2c195570bb49f5550306616bfc77ab9ca0252fff5e`. The original compulsory profiling used 180 curves, B1=90000, 42 s timeout per component; p−1 and p+1 checks at B1=350000 did not replace ECM. A shared 913-bit residual was left unfactored. Forest budgets are soft and check between iterations.

The [supplement](AssistTwentyTwoSupplementPacket.json) / [receipt](AssistTwentyTwoSupplementReceipt.json) certify the final twelve leaves, with 562 exact-used ECPP chains and 363.48 s total, SHA-256 `b5f5f72f34a13c0473d7d1ebe18cd89b6b1f58aafed809c03a19373158e29459`. The `h2:k4` cold floor is 2403. The eleven `h2:k6` floors in axis order are `2431,2405,2435,2403,2442,2406,2453,2407,2441,2417,2430`. The exact union of the seven individually verified receipts now has **zero open paths and closes the whole first fibre f22**. This does not claim the whole `(7,24)` key or a shard. The fixed-roster [cold join](AssistTwentyTwoJoin.py) rechecked each packet and reproduced whole coverage in 206.755 s: [standalone union receipt](AssistTwentyTwoUnionReceipt.json).

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round9/AssistTwentyTwoJoin.py
```

The [producer](AssistTwentyTwo.py) contains the exact-profile, targeted split, and offline packet assembly. Discovery outputs provide the [h2 split](AssistTwentyTwoH2SplitA.json), [h10:k2 split](AssistTwentyTwoH10K2SplitA.json), [h2:k6 split](AssistTwentyTwoH2Under6SplitB.json) and [h2:k4 direct candidate](AssistTwentyTwoH2Under4Direct.json). Only cold verification and the exact union count toward closure.
