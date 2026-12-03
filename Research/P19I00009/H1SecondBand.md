# Lower-band h1 follow-up: 21 more exact pairs

[The verifier](H1SecondBand.py) reconstructs the [joint guard](H1OwnerGuard.md), then selects all 43 pairs with decimal cost floor in `[2370,2385)`. This is disjoint from the 39 higher-floor pairs already excluded by the separately cold-replayed [near sieve](H1Near.md), [joint capacity](H1NearJoint.md), and [rough parity](H1RoughParity.md) packets. The checker verifies the exact set union of those earlier receipts; their arithmetic can be replayed through `H1RoughParity.py --finish --check`.

For each newly selected pair, factor out the entire support of primes up to four million from the prepaid output. Odd valuations of authenticated primes above the exact owner pool contribute extra ordinary copies. Independently, each peeled nonsquare block contributes an extra prime greater than four million; when the blocks are not pairwise coprime use only the whole-product parity. The two charges are disjoint and outside the jointly priced owner pool. Reserve them **before** computing the compatible receiver vectors. This ensures the remaining known-owner options are all affordable at the same time.

The [receipt](H1SecondBandReceipt.json) excludes 21 of these 43 pairs: 3 by parity size and 18 by joint owner capacity. It retains 22 selected pairs. The total `(18,1), v3=0` least-prime complement decreases **2,496 → 2,475**. No original second cell is excluded.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1SecondBand.py --check
```
