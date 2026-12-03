# Nine additional high-floor exclusions for h1, `v3=0`

[The near-threshold checker](H1Near.py) recomputes the complete [joint owner cover](H1OwnerGuardJointReceipt.json) and selects its 39 pairs with exact decimal lower-bound floor at least 2385. For each, it tests primes between 1000 and 100000 other than the already paid owner 4241. An authenticated ordinary prime with odd valuation in `D` owes another copy. These bases are disjoint from all previous ordinary owner upgrades and from the fixed rows; their product may therefore multiply the prior size floor, without charging a prepaid factor again. The exact test is strict, `max(XD,10^floor)·premium > 10^2400`.

After 367,497 prime divisibility checks, the [receipt](H1NearReceipt.json) excludes nine exact pairs and leaves 2,526 across the whole `v3=0` cover (including the 2,496 unselected pairs). This is a localized reduction, not a whole-cell closure.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1Near.py --check
```
