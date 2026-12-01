# (11,6) exact fiber packet

Freeze: `b432094fc9f9811f2a35c4e36bad1884f19ba519`. Let `N` be an odd perfect number with `N ≤ 10^2400` in canonical root 11, so `7,19 ∤ N`, and `v_11(N)=6`. Since `σ(11^6)=43·45319`, `T=45319` is forced and is not Euler (`T ≡ 3 mod 4`). The exact first-pivot domain, recomputed from size, Euler shape, bans, and valuations, has 98 values (the raw size tail starts at 514). The frozen historical and morning disjoint certificates account for 21+36 of them. Both targeted `f=32` and `f=150` appear in the remaining set of 41. This says nothing by itself about global completeness.

## `f=32` complete fiber — verified

The offline standard-library cold run returned exact decimal floor **2439** in **481.422 s**. The certificate has 11 roots, 16,187 owner edges and head 64; its SHA-256 is `2f24f54f62249f4b0df54ea1bbaa12357366e5d3c12d813ff31756e86b56dfbb`. Removing the single verified fiber from the frozen ledger gives **58/98 closed and 40 remaining**. The key and its shard remain open; there is no complete key or new closed shard. See [the certificate](Fiber32.json) and [the receipt](Replay.json).

The forest directly prices the exact rows `(11,6),(45319,32)` without extra divisibility or nondivisibility assumptions. Thus a successful strict `L > 10^2400` check covers **all** unknown exponent choices for the induced primes; no conditional result on a split exponent is used. Its crucial root is the 80-digit prime

```
10747654374769561327573950571240250329648334218731909062543061072893440555818271
```

The verifier recomputes its divisibility of the forced divisor, checks prime certificates offline, and evaluates the forest independently with the frozen Compose implementation and the GeminiMorning integer recurrence. The two implementations share the certificate data and frozen primality banks; the recurrence results must agree as exact integers, not just their digit counts. PARI was used to discover primality certificates, but is not required or loaded by the verifier.

## Reuse

1. Split `σ(T^f)` into its known prime factors and unresolved quotient. Keep the whole quotient in the forced divisor, even if its factors are unknown. A probable prime or database label is not a proof.
2. Use a certified large root explicitly: its legal exponent minimum and its outgoing divisors can materially strengthen the floor. Recompute the target's bans, support and one Euler slot, after adding/promoting a root.
3. Compact by discarding subtrees never visited by the dynamic program and cold-reprice; do not presume any monotonicity after changing the support product. Reject or repair historical bank entries that do not satisfy the declared ECPP verifier.
4. For a forced split pivot, take it out of the root-price product and multiply by its fixed power and stripped odd divisor sum; an odd pivot exponent spends the Euler slot, so the other roots use the no-Euler bound. Independently reconstruct the exact finite domain and the size tail. Report remaining cells on that same axis; counts from intersecting axes must not be added.

## Replay

From repository root with the packet at `Research/Key11x6`:

```
python -I -S -B Research/Key11x6/Verify.py
```

`--repo` may explicitly point to another checkout of the frozen inputs. The default program has no network or third-party package dependencies. For optional exact `gmpy2` acceleration, omit `-S` and pass `--gmp`. Leaving out `--output` makes replay read-only; a run can be bounded with `--seconds` and an optional timezone-qualified `--deadline`.
