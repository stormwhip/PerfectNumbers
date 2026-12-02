# `(31,268)` origin: exclude Euler exponents 33 and 29

The [previous cap](Origin37Proof.md) allows only `α≤33`. At 33, the frozen small-base table leaves 54 necessary bases. The cited monotone size inequality is already strict at 145,088; checking the finite interval below this threshold adds 81 necessary large bases (all at most 2753). The recorded `q=17` scope was already reduced to `{1,13}` by the inherited [small-base proof](OriginCapProof.md). The other 134 bases are exhausted by the [exact output ledger](Origin33Factors.json). For `q=29`, the [abundance lemma](Origin29Proof.md) also excludes 13 and forces `v_3≥6`; the two-level account uses both facts without charging 5 separately. The minimum bound may have decimal floor 2400; every exact rational inequality is nevertheless **strictly greater** than the bound.

For Euler exponent 29 there is one pinned small-base option, `q=617`. The global large-base cutoff is 980,200. A residue-dependent monotone cutoff is then computed once per exact pair `(v_31(σ(q^29)),v_3229(σ(q^29)))`. Exact primality, congruence, and divisibility tests below 980,200 leave six large options, all with flow `(1,0)`. Each of the seven remaining Euler bases forces one named ordinary prime below `2^64`; its exact supply-adjusted mass gives a strict decimal floor of at least 2415. The full remaining origin cap is now **`α≤25`**. The origin and both axes remain open.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin33.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin29Layer.py
```

Neither replay requests factorization from an external service. Large supplied roots use certificate-backed Pocklington with recursive verified factors and exact witness equations. For a named owner with the least admissible exponent, additional child primes can be charged only in that exponent branch, using disjoint outputs; with any larger exponent, the owner's own exact minimum price is used instead.
