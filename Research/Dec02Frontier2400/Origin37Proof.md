# `(31,268)` origin: exclude the entire Euler exponent 37

The previous [origin result](Origin61Proof.md) leaves `α≤37`. At `α=37`, the pinned finite small-base table gives 51 possible bases up to 1000. The inherited monotone tail is already strict at 34,218; exact primality, banned-divisor and integer size tests leave ten more bases, all at most 1153. The [certificate](Origin37Factors.json) and [verifier](VerifyOrigin37.py) exclude all 61, so **`α≤33` at the origin**. This is not an exclusion of every origin case.

For each base, the certificate identifies distinct ordinary primes forced by `σ(q^37)`, disjoint from the two rough blocks and both fixed rows. For roots `<2^64`, deterministic primality suffices; for larger roots, the checker verifies each recursive Pocklington factor, witness, complete partial product, and strict square bound. The remaining ordinary sources are priced by the frozen 39/20 inequality after excluding all explicitly charged rows. The fixed-row flow from the Euler base, if present, is subtracted from the required supply exactly as in the preceding origin proof.

The four limiting bases `5,101,149,617` need a short second layer. For each selected ordinary owner, we either keep its least admissible exponent and buy the specified emitted child primes, or use the minimum exact price among all strictly larger allowed even exponents. Child bases are kept disjoint from the compulsory roots, the rough blocks, the fixed rows and all sibling bundles. The minimum of the two alternatives is therefore a valid contribution; every one of the four combined exact bills is strictly above `10^2400`.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin37.py
```
