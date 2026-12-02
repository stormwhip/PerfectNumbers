# Complete pure-output tail at q ≥ 10^26

Use the [small zero-return emitter origin scope](Proof.md): `q∥N`, `q∤D`, `q>10^8`, both target valuations of `q+1` zero, and its unique ordinary emitter `r^h` with `r≤10^8` has both target valuations zero. Then **`q<10^26`**, a strict improvement over the earlier scoped cap `1.3734·10^26`. This is not a complete Euler-origin or coordinate exclusion.

The [tail geometry](Tail.md) gives `q=σ(r^h)`, prime length `h+1`, and five windows with 187,169 raw integer base positions above the exact endpoint `Q=10^26`. The [cold verifier](PureTail.py) independently enumerates those integer windows, proves `r` prime deterministically within 64 bits, and checks exact size, residue, bans, and exteriority. **2,933** pairs pass. For **2,678** of them the verifier finds a strong compositeness witness; a strong-test pass is not accepted as a primality certificate. All **255** remaining rows have a fully checked negative price whether or not their `q` is prime. [The witness ledger](PureSatellites.json) cannot omit or add an admissible strong-test survivor, because the verifier compares the keys to the complete reconstructed set. The canonical LF ledger SHA-256 is `ea6f62703517739249677673062ad3562ed4d4e377d2333a1e3e374c3eb8c8a4`; typed integers and duplicate object, candidate, and smooth-case keys are checked.

Let `F=X^40 D^5 Y^78 10^1200` and `H=B^40 2^594`, as in the emitter budget. The raw ordinary bank remains an upper loss bound after removing charged satellite owners. Every certified named satellite is a prime in `(q+1)/2`, hence has an actual ordinary positive even exponent, distinct from `q,r` and the fixed and banned primes. Its input is accounted using the exact minimum `net(t) = min (t^a)^20/g_t^39` over all permitted ordinary exponents (and the certified output multiplicity as a minimum when needed).

* For **250** triples, exhibit a prime `t>10^8` exterior to `D`. This owner is outside the internal reserve and the small leave-one-out premium. At scale 40, compare `F(qr^h)^40 net(t)^2 > H`. Every asserted large prime is proved by deterministic 64-bit primality or recursive Pocklington; only actual divisibility, not the purported factorization of any uncharged quotient, is used.
* For **five** smooth triples, prove the complete prime factorization of `(q+1)/2`, with all primes small, exterior to `D`, and mutually distinct as owners (allowing multiplicities in their forced output). Here **drop the entire leave-one-out `10^30` premium** before buying these ordinary rows. The verifier compares `F(qr^h)^40 (∏ net(t))^2 > H·10^1200`. This product is over distinct actual input rows, so no overlap with the internal reserve or the emitter is charged twice.

Thus all relaxed survivors fail without relying on probable primality or any online database. The more expensive interval `10^20≤q<10^26` is outside this certificate.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/PureTail.py
```
