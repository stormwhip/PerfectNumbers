# Complete exclusion of `(19,46), v_q=6`

Let `N <= 10^2400` be odd perfect, with exact root `v_19(N)=46`. Set `q=σ(19^46)=70169234660105574400577005075855017842743056666917902427141`; `q` is a certified forced prime. **This packet excludes all of `v_q(N)=6`, without assuming an Euler exponent, position, support pattern, or any unproved factorization.** It does not exclude `v_q(N)=10` or `12` and closes no complete key or shard. The separate `(19,30)` and `q^12` contributions do not enter this exclusion.

## Exhaustive projection and disjoint accounting

Let `A6=2247860239402417332211` and `D=1252106774386973`. Both are certified prime factors of `σ(q^6)` and are forced. The frozen three historical verifiers are replayed from source, not inferred from their tables. The high-end five exact A6 children and the alternate `D` projection are exhausted for all Euler exponents/positions: for the lines where only a strict high-Euler price is known, the relevant historic verifier explicitly checks all compatible linear Euler valuation/interior/exterior windows. The special `D=1` is covered by its separate exact tree. Thus all possible exponent pairs are in the complete `14 × 17=238` necessary rectangle, namely even `v_A6=2..28` and even `v_D=2..34`. The frozen code also checks the eight high `q^10` children, but their counts are outside this rectangle and do not enter this proof.

The following exact accounting is rebuilt in [VerifyQ6.py](<VerifyQ6.py>):

| Disjoint class | Excluded pairs | Remainder |
|---|---:|---:|
| Frozen direct state contradictions | 38 | 200 |
| Frozen ordinary/Euler-optional forests, dual replay | 143 | 57 |
| Previously published fresh roots, dual replay | 12 | 45 |
| Initial new certificates, dual replay | 4 | 41 |
| Updated witness-growth pass | 24 | 17 |
| Complete support truth cubes and recursive exact pivots | 17 | **0** |

The arithmetic verifier independently rebuilds every fixed sum, root primality and coordinate; exact graph structure, every true enabled owner edge and valuation, and lower bounds are replayed. It checks all set equalities, duplicates and exact complements. Confirmed not claimed: the separate frozen `alpha>=5` price exclusions in the 238-cell matrix are **not** added to any count above; only the direct/forest variants excluding all placements appear.

## Final certificate order

- [Certificates.json](<Certificates.json>): first four q^6 cases (its unrelated key/level sections are ignored by the full-q^6 checker).
- [GrowthCertsV2.json](<GrowthCertsV2.json>): next 24 q^6 cases, distinct from the first four.
- [Q6Final.json.gz](<Q6Final.json.gz>): 17 remaining exact pairs, each with a complete small-support cube. Terminal abundance proofs use exact rational comparisons and at most one Euler discount. Ordinary forests have two recurrences; stronger forests combine exact admissibility/incoming caps with disjoint parity. Progression roughness checks use proper cyclic order for a primitive prime factor and include every compatible integer in their stated finite windows. Some support branches carry more exact pivots; the checker derives a support-disjoint tail and verifies the entire set below the minimum tail recursively. [The recursive exhaustion argument](Q6ClosureOutline.md) explains that tail argument.

The last coordinate `(v_A6,v_D)=(12,2)` uses support tags 5 and 21 among the previously unresolved leaves, in the bit order `(3,5,7,11,13)`. A 15-digit pivot `1609126413025321` and the 22-digit pivot `1458889129020514260109` (individually certified) support the last branch layers. In mask 5 the former's true exponent 2 and the latter's true exponents 2 and 6 were closed last, using exact witness-directed newly certified 64-bit or ECPP nodes; the verifier does not rely on how any witness was discovered. The data cover all other exponents, including the monotone tails, not just these last exhibited minima.

## Cold replay

Run from the repository root with stock Python 3.11+. The proof data are bundled locally or loaded from the pinned [dependency graph](Q6DAG.md). Text pins normalize CRLF to LF; compressed inputs are hashed unchanged:

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/NineteenDomains/VerifyQ6.py --repo .
```

The compressor, PARI, ECM, and C++ scanner are not required for this q^6 replay. Do not use `--allow-open` to claim complete exclusion. The terminal line must be `PROVED FULL FIRST FIBRE (19,46) v_q=6 ONLY` with the exact accounting. Frozen source commit `b432094fc9f9811f2a35c4e36bad1884f19ba519`.
