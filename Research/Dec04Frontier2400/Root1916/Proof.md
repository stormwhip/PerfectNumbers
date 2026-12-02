# Canonical (19,16): exact first-fiber proofs

**The key remains OPEN.** The two axes below overlap, so marginal fiber counts cannot be interpreted as a count of joint cells, full exponents, or shards.

## Certified factorization and domains

The complete identity is

`σ(19^16) = 304465936543600121441 = 3044803 · 99995282631947`.

Both factors are deterministically certified as unsigned 64-bit primes; both are `3 mod 4`, so their positive actual valuations in an odd perfect number are even. For either pivot `q`, put `A=σ(19^16)`. Its exact valuation `f` is bounded by `19^16 (A/q) q^f ≤ 10^2400`, since this quantity divides the hypothesized number. Enumerate that entire monotone interval, retaining equality. For even `f`, let `X=19^16q^f` and `S=Aσ(q^f)`; reject fixed-prime oversupply, `S>2X`, or `X(S/gcd(S,X))>10^2400`. These tests are necessary, not sufficient, for an odd perfect completion. There are no canonical banned primes for root 19.

| Pivot | Complete arithmetic-live first domain | First strict raw tail |
|---|---|---:|
| `3044803` | all 91 evens `2..182` | 365 |
| `99995282631947` | all 42 evens `2..84` | 170 |

The [offline replay](Replay.py) rebuilds both domains in two ways (standalone integer code and the frozen Compose state). It independently builds the two-axis joint domain using the same necessary arithmetic on the three exact rows; **1,884** cells survive before marginal exclusions. A cell is excluded if *either* of its valuations has a replayed marginal certificate, counted once as a union. It then replays the separate certificates for exact joint cells, requiring each to be in the residual and not already covered by either marginal; no arithmetic-live cell is counted twice. Projecting the final residual back to either axis can remove a whole valuation not covered by a standalone marginal certificate.

## Exact proof packet

The [cold replay receipt](Receipt.jsonl) exited 0 in 203.764 seconds and records 17 standalone complete smaller-axis fibers and 13 standalone larger-axis fibers, excluding 312 of the 1,884 joint cells. The 36 additional checked joint certificates are disjoint from that union, leaving 1,536 joint cells. The smaller-axis projection gains `f=172` from its two direct cells and thus excludes 18 of 91 valuations; the larger-axis projection excludes 13 of 42. The producer searches with independently checked donor and cyclotomic factor hints; the replay does not read hints, FactorDB, WSL, or scratch state. Registry chains are verified offline down to deterministic MR64. The larger-axis `f=60` and `f=66` proofs depend on 775- and 876-digit subjects with 108 and 115 ECPP levels, respectively; exact affine replay uses substantially more time than the other certificates. Every claimed complete fiber must pass the stock V22 verifier with no open endpoints. In particular, the smaller-pivot `f=134` tree checks 3,625 closed leaves (73 forest leaves), and the larger-pivot `f=54` tree checks 1,021 closed leaves (75 forest leaves). The certificates do not lift from exact to divisible assertions.

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1916/Replay.py
```
