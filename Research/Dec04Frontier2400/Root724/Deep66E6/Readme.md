# Eighteen exact exclusions in `(7,24):66:2:6`

The [offline checker](Check.py) replays the [earlier continuation](../Deep66Further/Receipt.json) and verifies that third exponent 6 is indeed still open in the exact `f=66:g=2` partition. Under canonical root 7, `19 ∤ N`, and `N ≤ 10^2400`, the exact prefix includes `31280679788951^66`, `1081537858538993882401847^2`, and `595311860829152636957^6`, in addition to `7^24`.

The exact divisor output forces both 2551 and 2801, each to at least its first power. The bare bound has base-10 floor 2109, and charging those two at their forced minima gives abundancy about 1.167540685, not a contradiction. The [packet](Split2551.json) splits on certified prime 2551. The regenerated exact domain is `{2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42}`; the monotone bare size tail begins at 87.

**18 of 19** are excluded. Seventeen forest leaves independently give equal exact integer lower bounds strictly above the budget (base-10 floors 2402–2821). At exponent `14`, the distinct forced primes 3, 5, and 13, with valuation at least one each, give exact abundancy excess at least `0.011044746`; they are not treated as exact exponent-one components. Only `v_2551(N)=2` remains open. The bounded discovery forest for that branch attained floor 2137, which is a result of that search, not an upper limit on what other methods could prove.

There is **no complete third exponent, first fiber, key, or shard credit** from this packet. Other first/second-scope residuals are unchanged. The [receipt](Receipt.json) pins the inherited and local proofs, while [tests](Tests.py) confirm the open branch and reject an unforced abundance atom or out-of-domain split value. [PackStage.py](PackStage.py) is discovery-only.

```sh
python -I -S -B Research/Dec04Frontier2400/Root724/Deep66E6/Check.py
python -I -S -B Research/Dec04Frontier2400/Root724/Deep66E6/Tests.py -v
```
