# Exact T-return tail on the common Φ19 carrier

Let `Z=Φ19(T)/(19·42409)` for the fixed `(18,1)` seed, and let `q` be any prime divisor of `Z`. The [checker](H1CarrierTail.py) proves that an affordable ordinary power `q^u` never contributes more than **8** to `v_T(σ(q^u))`. This cap does not assume a factorization of `Z` and does not use absence of 3; the same assertion applies to positive 3 heights as long as the other fixed conditions and the budget are preserved.

Every prime divisor of `Z` has `ord_q(T)=19`: the index prime 19 is absent from `Z`, and the possibility `q|T−1` only gives that index prime. All divisors of `Z` are therefore `1 mod 38`. The [stock input routine](H1Five.py) computes `Z` exactly and excludes all prime divisors at most one million by a product-GCD. Affordable even `u` have `u+1<T`, so if `T` divides the output, the order `d=ord_T(q)>1` is odd, divides `T−1` and `u+1`, and satisfies `(10^6+1)^(d−1)≤10^2400/X`; there are just 35 candidate orders.

If `T^9` divides the output, write `m=T^9`. The class of `q` modulo `m` is one of the primitive lifted roots `r` for its order `d`. Each root list has verified cardinality `φ(d)`, distinct simple classes of exact order `d` modulo `T`, and satisfies the lifting congruence. With `c=Z/q`, we also have `c≡Z/r (mod m)`. Combine each class with `1 mod 38` for both `q` and `c`. At least one of `q,c` must be at most `floor(sqrt(Z))`. On the direct side `q` also obeys `q^(d−1)≤10^2400/X`. The [exact receipt](H1CarrierTailReceipt.json) contains zero eligible small-side candidates across the full set, so no trial division is needed. All valuations above the tested cutoff imply the tested congruence and are excluded with it.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1CarrierTail.py --check
```

This is a cap on a particular class of emitters, not an exclusion of any complete 3-adic layer or of the original `(18,1)` cell.
