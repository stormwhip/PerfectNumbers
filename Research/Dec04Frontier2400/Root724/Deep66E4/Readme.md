# Nine exact exclusions under `(7,24):66:2:4`

This disjoint continuation of the [earlier residual](../Deep66Further/Receipt.json) fixes exact valuations `v_7=24`, `v_31280679788951=66`, `v_1081537858538993882401847=2`, and `v_595311860829152636957=4` under `19 ∤ N` and `N ≤ 10^2400`. The [checker](Check.py) reconstructs that inherited scope and cold replays the local exact assignments. It does not touch the separate third-exponent-6 residual.

The divisor output forces `632591`, a certified prime congruent to 3 modulo 4. The [split packet](Split632591.json) covers nine of 14 directly compatible exact exponents, before the bare monotone tail at 66. This split was chosen instead of the third-exponent-2 candidate `161233`, whose direct domain has 22 exponents.

* Closed: `{6,10,14,20,22,24,28,30,32}`. The two checked forest recurrences give equal integer bounds with base-10 floors 2402–2623. Owner labels are unique and forced roots are validated; larger primes use checked embedded ECPP.
* Open: `{2,4,12,16,18}`. A bounded single discovery job attained size floors 2329, 2385, 2367, 2340 and 2393 respectively. These are bounds from that search, not impossibility claims. No immediate minimum-abundance hit appeared by trialing forced primes below 2500 in these five branches.

No complete third exponent, first fiber, key, or shard is claimed. The [pinned receipt](Receipt.json) binds local evidence and the inherited scope. The [tests](Tests.py) verify the exact residual and reject a substituted out-of-domain branch.

```sh
python -I -S -B Research/Dec04Frontier2400/Root724/Deep66E4/Check.py
python -I -S -B Research/Dec04Frontier2400/Root724/Deep66E4/Tests.py -v
```
