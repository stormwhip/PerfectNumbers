# Historical monotone nogoods: independent replay

This is a proof-reuse experiment, not a new proof that any complete first-pivot fiber, key or shard is closed. It checks a deliberately limited historical subset: the single exponent-class plus support clauses in [UniformClasses.json](../NightUniform/UniformClasses.json) and paired exponent-class clauses in [TwoClasses.json](../NightUniform/TwoClasses.json). It skips owner forests, exclusions that require absent primes, all other NightUniform packet types, and any method whose premises cannot be represented by these positive atoms. [Replay.py](Replay.py) uses only the Python standard library, independently of the historical verifiers or discovery code, and binds all four inputs by SHA-256 after normalizing CRLF to LF.

## Proof and reuse boundary

Write `Class(p,h)` for an **exact** valuation `p^e || N` with `h | e+1`, and `Present(q)` for `q | N`. An OPN cannot satisfy any certified conjunction `Class(p,h) ∧ Present(q)` or `Class(p,h) ∧ Class(q,k)`. These are monotone in the set of known facts: adding compatible exact or support facts never invalidates a matched rule. Replacing an exact exponent, or treating a lower bound on it as an exact class witness, is not a monotone extension. The proof of a rule has no canonical-order or size premise.

For `Class(p,h)`, with `h` odd, the odd geometric sum `σ(p^(h−1))` divides the actual divisor sum `σ(p^e)`, and `I(p,e)=σ(p^e)/p^e ≥ I(p,h−1)`. For a pair of classes on distinct bases, multiply their geometric sums: they divide distinct factors of `σ(N)=2N`, so valuations of any overlapping witness prime add. Certify only explicitly supplied odd prime factors; omit the two known bases from the forced-product pricing to avoid double counting. For each remaining certified prime `r`, its valuation is at least the supplied-output multiplicity `c`. Charge the least even exponent at least `c`, allowing the largest discount from substituting just **one** legal Euler exponent (`r ≡ a ≡ 1 mod 4`), or no discount. If an exact case already assigns the Euler slot, allow no discount. Each check is an exact rational comparison strictly above 2.

For `Present(q)` alone, use its forced multiplicity from the first geometric sum (at least one). Regenerate the full ordinary and eligible Euler exponent domains up to the row's cutoff, plus the first exponent strictly above the cutoff in each legal progression. A finite exact `q` exponent contributes its divisor sum; a tail uses only its increasing abundancy at the first tail exponent and **never** that exponent's divisor sum. Together the rows cover every possible `q` valuation, with no guessed factorization or omitted parity case.

## Measured applicability

Replay validates **18** support-class records (148 finite/tail witnesses) and **247** double-class records. One opposite orientation certifies the same conjunction, leaving **264** semantic rules. The smallest exact excesses above 2 round down to 101,073 and 203,772 billionths, respectively.

The census uses each historical exact key plus one small forced pivot from the rule alphabet, reconstructing the possible pivot valuations through 80 from the exact geometric sum and Euler legality. This is a bounded applicability probe, not a complete historical fiber enumeration. The basic control rejects canonical bans, exact valuation overflow, exact size overflow, and exact-row abundancy; the strong control additionally charges forced primes up to 1,000 with correct Euler pricing. Neither replays earlier proof ledgers, so a hit after the strong control is not a claim that the cell was previously open. Hits count unique exact cells, not rule matches. The two snapshots overlap and must not be added together.

| Frozen benchmark | Candidates | Basic survivors / hits | Strong survivors / hits |
|---|---:|---:|---:|
| [Midday](../Midday/Delta.json), 244 keys | 896 | 820 / 41 | 778 / 6 |
| [ClaudeOpus](../ClaudeOpus2400/OpenFrontier.json), 42 keys | 420 | 384 / 8 | 369 / 0 |

The *same* rule `Class(31,5) ∧ Present(3)` applies across `(19,14)` and `(19,44)` at all eight tested `v31 = 4 mod 10` values per key. The strong control already catches all 16; this is reuse evidence, not marginal improvement. The six marginal Midday hits are `v5 = 25,33,37,61,73` under `(11,24)` and `v5 = 1` under `(11,34)`, covered by different 11-class rules. No double-class rule fires in these two bounded cohorts. The [receipt](Receipt.json) identifies every hit and reports zero complete-fiber/key/shard claims.

## Reproduce

From repository root:

```sh
python -I -S -B Research/SharedLemmas2400/Replay.py
python -I -S -B Research/SharedLemmas2400/Tests.py -v
python -I -S -B -O Research/SharedLemmas2400/Tests.py -v
```

[Tests](Tests.py) independently compare the replay with the frozen receipt, exercise the same rule across two keys and check missing premises and wrong sibling exponents. Mutations cover incomplete and falsified tails, a prime dividing only the tail endpoint's divisor sum, invalid witness atoms, a lower bound that fails with the required Euler discount, and invalid exact-context syntax. Additional fixtures check one (not two) Euler discounts and additive multiplicities from overlapping outputs. Rejection checks remain active under `-O`.
