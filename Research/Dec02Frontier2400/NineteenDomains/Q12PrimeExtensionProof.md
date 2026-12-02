# Segmented exact prime progression for q^12, level (25,10)

This is an additive check after [the prior joint replay](JointProof.md). It exhaustively checks divisibility of `Z=Φ13(q)` by every possible prime `s≤1,023,003,350,461`. A possible divisor has `s≡1 mod 26` because `s=2,13` are excluded exactly and otherwise `q` has multiplicative order 13 modulo `s`. It suffices to scan the entire integer index interval `1≤k≤39,346,282,710` for `s=26k+1`.

The new [C++ scanner](<Q12PrimeRough.cpp>) skips only certified composites. It sieves trial primes `p≤sqrt(max_s)` by the elementary Eratosthenes sieve. For each prime `p≠2,13` the unique class of `k` for which `p|26k+1` is `k≡(p m−1)/26 mod p` with `pm≡1 mod26`. Marks start at `26k+1≥p²`, so do not remove prime `p` itself. Chunk-local marking and the seed sieve cannot skip any prime. Among unmarked candidates it computes `q^13 mod s` first and, if equal to one, full `Z mod s` by exact Horner reduction. Arithmetic is unsigned integers and nonoverflowing 128-bit modular multiplication; there is no floating-point threshold, probable primality, or assumption on the factorization of `Z`. A discovered divisor makes the command fail. The Python caller checks ordered, exhaustive, disjoint chunk endpoints and every exit status.

The parity-reserve lower bound `1,023,003,350,462` in the same exact emitter budget makes the `k=2,c=4` ordinary internal-emitter interval empty for level `(25,10)`; the verifier checks the exact preceding integer does not already suffice. The exterior source for this same level was already excluded. Thus the new total is **16 exclusions and 206 open levels** given the prior 15 exclusions. A separate exterior-emitter-only refinement loses `(37,7)` from its preceding 78 levels, leaving 77, but `(37,7)` is still open in the general (internal ordinary emitter) branch.

After replaying the frozen and prior joint proof, build fresh and run from the certificate directory:

```text
g++ -O3 -std=c++17 Q12PrimeRough.cpp -o q12_prime_rough
python -I -S -B -X int_max_str_digits=0 VerifyQ12PrimeExtension.py --repo <frozen-checkout> --scanner ./q12_prime_rough --workers 4
```

No scanner binary, untrusted discovery log, or packed prime table is needed. All dates are irrelevant to replay unless the optional operational `--run-bound` switch is supplied.
