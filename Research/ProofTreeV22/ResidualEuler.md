# Exact Euler subcases on additional live keys

[The main ledger](Results.json) keeps exact Euler pairs separate from full cells and four newly closed first fibers. No whole canonical key or shard is claimed.

## `(11,4):f214`: complete first-fiber exclusion

[Exact replay](Fiber214.py) first proves that any hypothetical Euler row on this first fiber has exponent one, lies outside `D`, and returns `v_3221(σ(q))≥141`. A distinct-owner ordinary valuation bank excludes nonlinear returns below 94, and lifted order classes exclude all nonlinear returns at or above 94. The same bank excludes linear returns up to 126; complement congruences exclude internal linear at every remaining depth. At exact exterior depth 127 all 312 bases surviving the mass and parity caps have compositeness witnesses. Four globally disjoint mandatory ordinary families have zero return here (checked order and index cost). Their naked input masses multiply with the positive-return bank, not with prepaid `D`. This removes exterior depths 128–140 exactly. For depth 141 or more, the exterior linear Euler prime has exactly one ordinary emitter. At zero emitter return, independent input mass or the exact [generalized back-edge inequality](../JointConservation2400/GeneralizedBackEdge.md#L7-L28) excludes it. At positive return, the corrected paid support and naked valuation budgets leave only `Φ215(3221)`: in all 757 surviving location cells, the lifted base and its cofactor cannot both fit. This closes the **entire** fiber with no factorization of that anonymous block or enumeration of millions of potential Euler primes. The pinned later ledger does not list this whole fiber as closed; some prior partial lemmas are reused.

## Three additional complete first fibers

- [`(11,4):f210`](Fiber210.py): a separate Pocklington chain prices the one large named forced satellite. All seven relaxed Euler bases at return 130 are composite. The later emitter census excludes 1,472 global back-edge cells and 1,229 local numerator rows, with ten exact short progression scans.
- [`(11,4):f212`](Fiber212.py): linear exterior Euler return is at least 131. The general back edge and a tighter nonzero `M` bound using the actual CRT base and top-up caps close the lifted ranges. Only one direct divisor test survives the filters and fails exactly.
- [`(13,4):f172`](Fiber172.py): mandatory zero-return outputs rooted at 3461 first raise the Euler-return floor to 112. The paid mass and generalized back-edge inequalities leave one coarse cell `(Euler return, emitter return)=(112,37)`; all four lifted order-five classes miss their affordable intervals. A small explicitly replayed Pocklington chain covers the one large named prime.

## `(3,6)`: two high-exponent slices

The historical [high-layer proof](../DualKeyBreakthrough2400/B/36/ProofHighTwo.md) and the two final exact lists [102](../DualKeyBreakthrough2400/B/36/LateHeights-102.json), [108](../DualKeyBreakthrough2400/B/36/LateHeights-108.json) cover `α>225` for `3^6,1093^2,398581^h` under bans `7,11,13,19,31`. The later [Flash residual table](../FlashOvernight2400/Keys3/Residual36.json) explicitly left all 19 pairs open. V22 checks each delivered pair from its own `bound 2400` exact seed with those bans; the historical coverage is needed only to derive the resulting exponent ceilings. The last two `(102)` proofs use two [offline ECPP chains](Certificates/E36Primes.json) for certified divisors of the Euler sums. FactorDB supplied discovery hints, not trusted proof evidence. The duplicate historical first-fiber count is unrelated.

| Exact ordinary row | Prior high pairs | New pair exclusions | Residual high pairs `(q,α)` | Consequent Euler ceiling |
|---|---:|---:|---|---:|
| `398581^102` | 13 | 13 | none | 225 |
| `398581^108` | 6 | 6 | none | 225 |

Replay all 19 trees with [Recheck](Recheck.py). The [lower-slice replay](Euler36Lower.py) also regenerates exact candidate censuses at exponents 221 and 225 from the checked ordinary scalar and Hensel return bounds. At 221 it closes **both entire exponent slices** (3+2 pairs). At 225 it closes 24 new pairs on `h102` and 18 on `h108`; two additional historical `q=5` closures are not counted. At 225 the remaining sets have 5 and 4 bases, respectively. Thus **47 new pairs** are disjoint from the 19 strictly above 225; other exponents including 1 remain open. The zero census at 209 is a direct `7|σ(q^209)` check and not an additional outcome count. A disjoint second packet at 185, 189, 197, 213 and 217 proves **112** more exact pairs (103 ordinary scalar, 9 independent trees); four historical `q=5` closures and the two empty 197 censuses are reported but not credited. Both lower packets total 159 new exact pairs below or at 225; combined with the 19 high-exponent pairs, that is **178 distinct exact pairs** in `(3,6)`, not whole prime-power fibers.

## `(31,268):f102`: fifth-power Euler origin window

The exact scope is `31^268∥N`, `3229^102∥N`, `N≤10^2400`, bans `7,11,19`, Euler row `Q^5` with `10,000,000 < Q ≤ 11,200,000` and `gcd(Q+1,31·3229)=1`. The interval is disjoint from the earlier [near receipt](../Dec02Frontier2400/VerifyOrigin05Small.py#L31-L36) and the old zero-return `Q>10^8` tail. We do not rely on blanket coverage below `10^7`: the linked near verifier uses step 84 and checks only one mod-3 class, whereas this packet enumerates both via step 28. We distinguish the origin test on `Q+1` from the **actual** return `(i,j)` of `σ(Q^5)`: the quadratic factors can make one coordinate positive.

| Actual return `(i,j)` | Eligible in window | New exclusions | Not closed |
|---|---:|---:|---:|
| `(0,0)` | 3352 | 2651 | 701 |
| `(1,0)` | 514 | 395 | 119 |
| `(2,0)` | 23 | 18 | 5 |
| `(0,1)` | 6 | 4 | 2 |
| Total | **3895** | **3068** | **827** |

The [receipt](Certificates/Origin31Fifth.json) names distinct exterior ordinary owners, never the Euler base, a fixed prime, a factor of the compulsory residual `D`, or an ordinary rebate owner. In 468 cases it splits one owner between `h=2` and every even `h≥4`; the former child triggers only named divisors of `r²+r+1` disjoint from all other charges. The [checker](Origin31.py) regenerates the full primality/congruence census, exact σ divisibility, ordinary bank, net prices and strict integer lower bound; no discovery factors or decimal floors enter the decision. Multiplying bank and named prices is sound here: the raw bank applies to subsets and the remaining ordinary subset is closed under the improved bank's two forced cubic rebates. Both refund primes exceed the window, hence are not `Q`; neither refund prime nor rebate parent may occur among named charges. With `Y=31^268·3229^101`, `m=31^i·3229^j`, remaining bank loss bounded by `2^k` at scale 20, and combined rational named price `w`, the exact strict test is `X^40 D^5 (Y/m)^78 Q^200 w² > B^40·2^(2k)`.

**Separate historical theorem dependency:** the `D^5` term is the [published 1/8 internal reserve](../Dec02Frontier2400/Reserve8Proof.md). The window checker does not replay its 126,454 capacity queries. To cold-check that theorem separately, use the command in that proof; `--consequences-only` does not check the capacity lemma. The explicit new receipt is independently replayed with:

```sh
python3 -I -S -B -X int_max_str_digits=0 Research/ProofTreeV22/Origin31.py
```

The same checker replays [four separate near-range witnesses](Certificates/Origin31Mod3.json), at `Q=1289,5153,7001,7757`, all `Q≡2 mod 3`, a class not enumerated by the cited historical near verifier. This is a concrete recovery of four pairs, not a claim about all omitted bases or proof that no other historical argument applies. The two packets have disjoint intervals.

A second disjoint window, `11,200,000 < Q ≤ 11,400,000`, checks the same restrictions. It excludes 455/571 with actual return `(0,0)`, 60/84 with `(1,0)`, and 1/1 with `(1,1)`: **516/656**, with 140 remaining. The third, `11,400,000 < Q ≤ 11,800,000`, excludes **1,048/1,309** and leaves 261: by actual return the counts are 900/1126 `(0,0)`, 1/1 `(0,1)`, 143/175 `(1,0)`, and 4/7 `(2,0)`. Rechecking globally disjoint square/tail choices multiplies local minimum costs without double buying. It closes **45 additional** pairs in the third window (2–4 splits each; no chosen split suffices alone). The third window therefore stands at **1,093/1,309** and all three total **4,677/5,860**, leaving 1,183. In the `Q≡2 (mod 3)` class alone they cover 1,528/1,962, 267/339, and 529/656 respectively, not a blanket exclusion. The combined replay shares the 1/8 reserve bank, independently verifies all interval censuses and packet digests, and never mixes counts with the four separate near cases.

Counts here are exact Euler pairs, not complete fibers or full return classes.