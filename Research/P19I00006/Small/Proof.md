# (19,18): low first valuations

Scope: odd perfect `N ≤ B = 10^2400`, `19^18 ∥ N`, `Q = σ(19^18) = 109912203092239643840221`, `t = v_Q(N) ≤ 9`. The [historical ECPP registry](../../Dec04Frontier2400/LowKeys/Registry.json) certifies `Q`, so `t ≥ 1`. Recompute exact first admissibility both by integer arithmetic and by the historical Compose path. The scoped domain is `1,2,4,5,6,8,9`; the historical [first-fiber proof](../../Dec04Frontier2400/LowKeys/Proof.md) does not close any of these.

## Certificates

| `t` | Forest packet | Roots | Edges | Excluded support |
|---:|---|---:|---:|---|
| 4 | [P19f4](P19f4.forest.json.gz) | 7 | 279 | `3` |
| 5 | [P19f5](P19f5.forest.json.gz) | 7 | 310 | `5` |
| 6 | [P19f6](P19f6.forest.json.gz) | 5 | 791 | none |
| 8 | [P19f8](P19f8.forest.json.gz) | 9 | 2567 | none |
| 9 | [P19f9](P19f9.forest.json.gz) | 14 | 69 | `3` |

A support exclusion is not an extra hypothesis: it follows from the exact minimum abundancy of the fixed prefix and the proved compulsory forest roots, together with the least parity-compatible contribution of that prime. The checker recomputes each strict inequality. It also checks that no child is a fixed or already-paid baseline base; roots are required by the exact prefix; each child has at most one parent, and all forest vertices reach a root. Labels used in the proof are independently checked by deterministic range-bounded MR64, ECPP or recursive Pocklington. Forest ownership indicates which row may activate a child, not unconditional presence of that child.

Given the true exponents, pay each active forest vertex and its sigma output away from the fixed/possible forest bases and already-paid residual support. Shared untracked factors in outputs can multiply because the product of the actual odd sigma rows divides `N`; none overlaps a charged vertex power. For the remaining forest, every active parent compels each owned child occurring in its odd output, at least to the actual outgoing valuation. At most one Euler component may be selected anywhere. For odd `t`, the Euler slot is already taken by `Q`; for even `t`, the forest also allows it outside the forest. Replay checks both the historical capped-head Compose recurrence (tail paid by bare power) and an independent parity-budget recurrence with no head truncation. Both require strict integer bounds above `B`. An incomplete factorization of a fixed sigma row does not make the forest unsound: only certified divisors become roots and the unpaid cofactor is charged once. In particular `t=5` does not require decomposing its residual cofactor.

For `t=8`, ECM discovery completed the fixed row factorization; the three factors newly used from the previously split Φ₉ block are `7673918477458357`, `2265733283125315997649618245538163`, and `557209730999118255842631126056592904556603811495400939354682526035342628093754835311`. Replay never trusts the producer or its labels: the packet certifies the primes and recomputes divisibility. No WSL, network, factor bank, PARI or other discovery dependency is needed to replay.

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Small/Replay.py
python -I -S -B Research/P19I00006/Small/Necessary.py
```

[Cold replay receipt](Receipt.jsonl) records individual SHA-256s, forest sizes and strict results. Use `--only 1-P35 2-E5 2-P7H3` or `--only 4 5 6 8 9` for selected packets.

## Optional discovery

On Linux or WSL with Python 3.11+ and SymPy:

```sh
bash Research/P19I00006/Small/Grow.sh 2 --branch E5 --head 220 --rounds 4
bash Research/P19I00006/Small/Grow.sh 8 --head 180 --rounds 20
```

[Grow.py](Grow.py) saves conditional forest candidates only in `Work/`, using current minimizers to choose rows for factoring. It can use the read-only bank under `/home/storm/opn` (override `--bank`) and optional PARI `gp` for ECPP discovery (override `--gp`). It also accepts one integer per line in `Work/<t>.allow` or `Work/<t>.hints` and ECM factor hints in `Work/ecm.<p>.<e>`; `--revisit` retries previously exhausted minimizing rows. Search and primality discovery can return incomplete results, growth is heuristic, and cached outputs are not evidence until checked by the cold replay. Staged tooling and factor/candidate caches are not part of this packet.

## Remaining scope

The common V22 initial screen used `4 s / 600 nodes / depth 8 / trial 75000`, the same options and only `Q` on the large-prime allowlist for all seven fibers. Independent replay leaves every screen open (open leaf counts respectively `593,588,596,593,595,588,596`). These reconnaissance trees are not relied on by the complete forests. The remaining **whole fibers** in this scope are `t=1,2`. For `t=1`, the [four-root forest with 1,757 edges](P19f1-P35.forest.json.gz) excludes simultaneous presence of `3` and `5`. Since `Q` occupies the Euler slot, both valuations are even. Minimum abundancy excludes `13` and `11` when both primes are present, so `σ(3²)=13` and `11|σ(3⁴)` force `v₃ ≥ 6`. The increased abundancy then excludes `31`; `σ(5²)=31` and `11|σ(5⁴)` force `v₅ ≥ 6`. These exact lower valuations imply 20 explicit small-prime exclusions and the forest closes the whole joint-support branch. For `t=2`, `5|N` forces exact `5^1` (Euler) and exact `3^2` by minimum abundancy. Under those exact rows, the [four-root forest with 1,896 edges](P19f2-E5.forest.json.gz) independently exceeds `B` in both recurrences; its extra support exclusions are derived by the same minimum-abundancy test. In the `5∤N` branch, a [six-root forest with 2,904 edges](P19f2-P7H3.forest.json.gz) excludes `7|N` together with `v₃ ≥ 4`. Hence the precise uncovered part of `t=2` is `5∤N` and either `7∤N` or `7|N, v₃=2` (the compelled base `3` cannot be Euler). The [necessary-support checker](Necessary.py) separately reconstructs the conditional exact rows and verifies that if `7|N`, then `11,17,23` are absent; if `v₃=2`, two fixed sigma rows each supply 13, so `v₁₃≥2` (in particular, 13 cannot be Euler at exponent 1). The prefix-only forests stayed well below `B` on the remaining branches, even with all certified fixed-row prime factors; further progress needs stronger branch-local abundance, return or forced-row bounds.
