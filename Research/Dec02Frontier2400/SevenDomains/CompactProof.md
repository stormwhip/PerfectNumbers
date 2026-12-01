# Forty-five exact cell exclusions from compact outgoing prices

The [domain certificate](Proof.md) expands 22 previously unresolved parent obligations. This separate packet excludes **45** of its 1,069 explicit children, spanning 20 parents, with **no parent closed**. It leaves 1,024 children among those same 22 parents. There is no overlap with the 154 previously explicit residual cells, and no canonical-key or shard closure.

For any child, let `X`, `S`, `D` have the meanings given in the domain proof. Let `P` be the authenticated prime factors of `D` found by exact GCD using the common prime pool in [Compact45](Compact45.json.gz). Remove all their powers from `D` to form `A`. Then each distinct compulsory `p ∈ P` contributes `p^a` at its actual exponent `a ≥ v_p(D)`, and `X·A` accounts for the other compulsory factors. For each such `p^a` also charge `C(p,a)`, the odd part of its geometric sum after stripping **every** prime in the support of `X·D`. In `σ(N)=2N`, the `C(p,a)` are distinct *sources*: equal prime factors contributed by two such cofactors add their valuations. Thus their product divides the complementary part of `N`, without any double charge against `X·A` or any `p^a`. Their cofactors need neither factorization nor primality.

The checker minimizes `p^a·C(p,a)` independently for each compulsory `p`, respecting parity, Euler compatibility, banned primes and the fixed rows' capacity. For each parity progression it evaluates at most 128 admissible candidate exponents; the first leftover raw power is a monotone lower bound on the entire unsearched tail of that progression. It minimizes over no named Euler (including exterior Euler) and every admissible single named Euler; if the exact pivot row has already fixed Euler, all the priced roots are ordinary. The resulting lower bound is validated separately on every target. A reported decimal floor of 2400 still represents an exact integer bound strictly greater than `10^2400`.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/Verify.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyCompact.py
```

The second [verifier](VerifyCompact.py) uses [forest core](ForestCore.py) for deterministic primality dispatch; this certificate uses only primes below `2^64` and gives no weight to factoring artifacts or discovery rank files. It binds the separately replayable [Domains.json](Domains.json) by LF-normalized SHA-256 `46411fc32a9368db0b872e52a0a05d0ff9427ca42bda9bda984ee67a5dceb176`. The compact certificate SHA-256 is `9b26b51e9d6134394100ff44e7c450ae3ef0fb7205c3e697c826663a97e8d165`; it contains 55 above-sieve primes actually used. Cold replay: `45 distinct strict cells over 20 parents; floor bounds 2400 2586`.
