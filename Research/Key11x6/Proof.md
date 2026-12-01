# (11,6) exact fiber packet

Freeze: `b432094fc9f9811f2a35c4e36bad1884f19ba519`. Let `N` be an odd perfect number with `N ≤ 10^2400` in canonical root 11, so `7,19 ∤ N`, and `v_11(N)=6`. Since `σ(11^6)=43·45319`, `T=45319` is forced and is not Euler (`T ≡ 3 mod 4`). The exact first-pivot domain, recomputed from size, Euler shape, bans, and valuations, has 98 values (the raw size tail starts at 514). The frozen historical and morning disjoint certificates account for 21+36 of them. Both targeted `f=32` and `f=150` appear in the remaining set of 41. This says nothing by itself about global completeness.

## `f=32` complete fiber — verified

The offline standard-library cold run returned exact decimal floor **2439** in **481.422 s**. The certificate has 11 roots, 16,187 owner edges and head 64; its SHA-256 is `2f24f54f62249f4b0df54ea1bbaa12357366e5d3c12d813ff31756e86b56dfbb`. Removing the single verified fiber from the frozen ledger gives **58/98 closed and 40 remaining**. The key and its shard remain open; there is no complete key or new closed shard. See [the certificate](Fiber32.json) and [the receipt](Replay.json).

The forest directly prices the exact rows `(11,6),(45319,32)` without extra divisibility or nondivisibility assumptions. Thus a successful strict `L > 10^2400` check covers **all** unknown exponent choices for the induced primes; no conditional result on a split exponent is used. Its crucial root is the 80-digit prime

```
10747654374769561327573950571240250329648334218731909062543061072893440555818271
```

The verifier recomputes its divisibility of the forced divisor, checks prime certificates offline, and evaluates the forest independently with the frozen Compose implementation and the GeminiMorning integer recurrence. The two implementations share the certificate data and frozen primality banks; the recurrence results must agree as exact integers, not just their digit counts. The new 11-level ECPP chain was also checked using the frozen projective verifier; its terminal prime is `2031808546519`. PARI was used to discover the chain but is not required or loaded by the verifier.

## Four zero-edge fibers — verified

The same strategy yields proofs with no owner edges: use the largest certified compulsory root alone, or a handful of certified roots when the single root is narrowly insufficient. An independent standard-library cold replay of all four took 135.484 s. See the [combined byte-hash-checked receipt](CombinedReplay.json) for this batch and `f=32`.

| Exact fiber | Largest root digits | Its least legal exponent | Roots | Owner edges | Exact floor |
|---:|---:|---:|---:|---:|---:|
| [72](Fiber72.json) | 283 | 4 | 1 | 0 | 2654 |
| [100](Fiber100.json) | 415 | 4 | 1 | 0 | 2924 |
| [108](Fiber108.json) | 462 | 2 | 6 | 0 | 2596 |
| [126](Fiber126.json) | 583 | 2 | 1 | 0 | 2928 |

The [single-invocation standard-library replay](FullReplay.json) returned these four plus `f=32` in 640.671 s. The controlling quantity is the least admissible exponent and the surviving outgoing factor, not just the digit count of the factor.

## `f=88` two-cell split — verified

The 394-digit compulsory prime `q` divides `σ(45319^88)`. Its exact finite domain is `v_q ∈ {1,2}` after support/conflict/size tests; the raw size tail starts at 5. At `v_q=1` its odd Euler divisor sum `(q+1)/2` is a multiple of 15. This forces both 3 and 5, contradicting the verified abundance bound. At `v_q=2`, a 765-digit certified prime `r ≡ 3 mod 4` divides `σ(q²)`; a single leaf for `r` suffices (no edges, floor **3643**). The 55- and 96-level ECPP chains for `q,r` were independently checked using affine and projective replays. The [certificate](Fiber88.json) passed standard-library cold replay in 169.172 s. All six fibers now give **63/98 closed, 35 remaining**, zero complete keys, zero newly closed shards; see the [combined exact receipt](CombinedReplay.json).

## Separate `f=150` no-3 subdomain

Here `3 ∤ N` is an additional hypothesis, not a universal consequence of the key. The forced pivot is `171318777253101916830673`; a FactorDB query on `σ(45319^150)` supplied a discovery hint, but the offline verifier checks its primality and exact divisibility. The complete legal finite domain is `k ∈ {1,4,9,10,12,16,18,21}` *under the no-3 hypothesis*. In the separate verified research packet (not part of the five complete-fiber count), four explicit child forests exclude `k=4,9,10,12`; conditional auxiliary pricing excludes `k=16,18,21`. The compact form, replayed in 729.297 s with GMP gcd acceleration, has tightest decimal floor 2429. The first-prime `k=1` Euler case remains open; the `3 | N` branch is not included. Neither may be counted toward a complete first fiber without further proof.

## Reuse

1. Split `σ(T^f)` into its known prime factors and unresolved quotient. Keep the whole quotient in the forced divisor, even if its factors are unknown. A probable prime or database label is not a proof.
2. Use a certified large root explicitly: its legal exponent minimum and its outgoing divisors can materially strengthen the floor. In the controlled `f=32` ablation, the same 16,187 owner edges and ten other roots remain unchanged; only the 80-digit root becomes an anonymous divisor of `D` again. The floor drops from 2439 to 2206. This root is `3 mod 4`, so exponent 1 is impossible. At its least legal exponent 2, the leaf charges `r²·strip(r²+r+1,U)` rather than just the existing single factor `r`; exponent 4 or higher is already more expensive from `r^v` alone. Thus the gain does not require factoring the 159-digit outgoing sum. Recompute the target's bans, support and one Euler slot after adding or promoting a root. The verifier's optional `--ablate32` checks this comparison with both integer engines (433.094 s with optional GMP acceleration).
3. Compact by discarding subtrees never visited by the dynamic program and cold-reprice; do not presume any monotonicity after changing the support product. Reject or repair historical bank entries that do not satisfy the declared ECPP verifier.
4. For a forced split pivot, take it out of the root-price product and multiply by its fixed power and stripped odd divisor sum; an odd pivot exponent spends the Euler slot, so the other roots use the no-Euler bound. Independently reconstruct the exact finite domain and the size tail. Report remaining cells on that same axis; counts from intersecting axes must not be added.

## Replay

From repository root with the packet at `Research/Key11x6`:

```
python -I -S -B Research/Key11x6/Verify.py
```

`--repo` may explicitly point to another checkout of the frozen inputs. The default program has no network or third-party package dependencies. For optional exact `gmpy2` acceleration, omit `-S` and pass `--gmp`. Leaving out `--output` makes replay read-only; a run can be bounded with `--seconds` and an optional timezone-qualified `--deadline`.
