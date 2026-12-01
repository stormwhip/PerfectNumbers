# `(31,268)` origin: excluding the entire `α=61` boundary

Under the [pinned origin bound](OriginCapProof.md) and `N≤10^2400`, only `q=5,29,53` can have exponent 61. The new check excludes all three and gives **`α≤57` at the origin**. It does not exclude an entire axis or close the key.

For each listed `q`, the verifier takes named prime divisors `r` of the exact Euler sum. They are outside the fixed rows and both rough blocks `A,C`. All are ordinary because the Euler base is fixed. For `q=29` it also replays the [abundance ban](Origin29Proof.md), which forces `v_3≥6` and excludes 13; the branch-dependent forced relevance of 5 need not be charged separately.

For a named row with even exponent `h`, compute exactly `m=31^v31(σ(r^h))·3229^v3229(σ(r^h))` by the multiplicative order and LTE (order one uses only the length). Minimize the rational price `(r^h)^20/m^39` over all compatible positive even `h` below the true size bound. For the remaining ordinary rows, the frozen 39/20 supply loss bound applies to **any subset**; removing the named bases prevents reuse of their mass or of their supply. Their prices are disjoint from the inherited `D^(1/12)` reserve because the named primes are outside `D`. The Euler row itself has zero flow to either target in these cases. Raising the combined bound to power 60 yields an exact integer comparison. No assumed full factorization is needed to certify the named prime divisors.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin61.py
```
