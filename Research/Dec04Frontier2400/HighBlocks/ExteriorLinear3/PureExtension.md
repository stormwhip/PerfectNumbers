# Extend the pure-output cutoff to 8·10^25

Exactly the hypotheses of the [small zero-return emitter origin theorem](Proof.md) and the [prior pure-output cutoff](PureTail.md) apply. **`q<8·10^25`** now follows in that same subcase. The new certificate is solely the disjoint band `8·10^25 ≤ q < 10^26`; its upper endpoint is excluded from the extension and belongs to the prior certificate. This is not a whole Euler-origin, key, or shard closure.

At the new endpoint `2(8·10^25)^2>W`; the earlier odd-cofactor argument still forces `q=σ(r^h)` and prime length `h+1`. The complete unfiltered geometry contains seven order/height windows and 552,524 raw integer base positions. The regenerated exact scoped filters leave 5,436 pairs in the new band. Strong compositeness witnesses remove 4,981. All 455 relaxed survivors are priced away:

- 446 by a forced ordinary prime larger than `10^8`, exterior to the prepaid blocks and disjoint from the small leave-one-out premium;
- 9 by the fully factored small forced output `(q+1)/2`, with the **entire** leave-one-out premium dropped before charging those small owners.

The [cold checker](PureExtension.py) calls the same verified reconstruction and disjoint pricing core as the prior tail. It rejects duplicate receipt keys, validates typed integers and proves the large satellite primes by recursive Pocklington. The [extension ledger](PureExtensionLedger.json) has canonical LF SHA-256 `dc72915e70fbc7995239a5a7bfc33c5c08293f512f10048998b3f7206775a451`.

For future work, the exact pure-output threshold from this particular budget is `floor(sqrt(W/2))+1=79288513826675024832856813`. Near that point, the current cutoff still leaves a small pure-output extension; below it, the argument alone no longer rules out a nonunit odd cofactor.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/PureExtension.py
```
