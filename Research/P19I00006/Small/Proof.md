# (19,18): low first valuations

Scope: odd perfect `N ≤ B = 10^2400`, `19^18 ∥ N`, `Q = σ(19^18) = 109912203092239643840221`, `t = v_Q(N) ≤ 9`. The [historical ECPP registry](../../Dec04Frontier2400/LowKeys/Registry.json) certifies `Q`, so `t ≥ 1`. Recompute exact first admissibility both by integer arithmetic and by the historical Compose path. The scoped domain is `1,2,4,5,6,8,9`; the historical [first-fiber proof](../../Dec04Frontier2400/LowKeys/Proof.md) does not close any of these.

## Certificates

| `t` | Forest packet | Roots | Edges | Excluded support |
|---:|---|---:|---:|---|
| 2 | [Exhaustive assembly below](#whole-t2-assembly) | — | — | none |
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

[Cold replay receipt](Receipt.jsonl) records individual SHA-256s, forest sizes and strict results. Use `--only 2` for the complete `t=2` join, `--only 1-P35 1-N35S22` for the conditional `t=1` packets, or `--only 4 5 6 8 9` for the other whole fibers.

## Optional discovery

On Linux or WSL with Python 3.11+ and SymPy:

```sh
bash Research/P19I00006/Small/Grow.sh 2 --branch E5 --head 220 --rounds 4
bash Research/P19I00006/Small/Grow.sh 8 --head 180 --rounds 20
```

[Grow.py](Grow.py) saves conditional forest candidates only in `Work/`, using current minimizers to choose rows for factoring. It can use the read-only bank under `/home/storm/opn` (override `--bank`) and optional PARI `gp` for ECPP discovery (override `--gp`). It also accepts one integer per line in `Work/<t>.allow` or `Work/<t>.hints` and ECM factor hints in `Work/ecm.<p>.<e>`; `--revisit` retries previously exhausted minimizing rows. The optional `--exact PRIME EXP` and `--min PRIME EXP` arguments are discovery-only refinements with separate checkpoints. `--saturated` incorporates justified output bans at fixed bases whose valuations are already fully supplied by the fixed prefix. Search and primality discovery can return incomplete results, growth is heuristic, and cached outputs are not evidence until checked by the cold replay. Staged tooling and factor/candidate caches are not part of this packet.

## Whole t=2 assembly

Write `S₂=10760206295810970254814774980512127221`. The compelled prime `3` cannot be Euler. We partition first by support of `5` and `7`, then assign only exact valuations or explicit lower tails:

| Parent branch | Exhaustive closure |
|---|---|
| `5` present | Minimum abundancy forces Euler `5¹` and exact `3²`; the [four-root, 1,896-edge forest](P19f2-E5.forest.json.gz) closes that entire branch, with its additional bans derived by replay. |
| `5` absent, `7` present, `v₃≥4` | [Six-root, 2,904-edge forest](P19f2-P7H3.forest.json.gz). |
| `5` absent, `7` present, `v₃=2` | Exclude the exact Euler rows [157¹](P19f2-P7V157.forest.json.gz) and [S₂¹](P19f2-P7VS2.forest.json.gz). Both primes are compulsory, so `v₁₅₇,v_{S₂}≥2`. If `v₇=2`, the fixed output already exhausts `3²` and the [saturated forest](P19f2-E7SAT3.forest.json.gz) closes the entire branch. If `v₇≥4`, exclude `v_{S₂}=2` by [this saturated forest](P19f2-H7S22.forest.json.gz), `4` by banned `5` output, `5` by minimum abundancy, `6` by [this forest](P19f2-H7S26.forest.json.gz), and `≥8` by [this forest](P19f2-H7H8.forest.json.gz). Values `3,7` violate Euler parity. |
| `5,7` both absent | The [exact `v₃=2` forest](P19f2-N57E3.forest.json.gz) closes with 4,702 edges; the [entire `v₃≥4` forest](P19f2-N57H3.forest.json.gz) closes with 4,679 edges. |

The arithmetic `v_{S₂}=5` uses Euler at `S₂` and the compulsory ordinary roots `13,37,103,157,211,183361` from the fixed outputs; accounting their squares with the exact prefix and minimum `7⁴` already gives abundancy greater than 2. Output saturation forbids only new contributions to a fully supplied exact base; it does not ban the base from support. The [smaller exact-7 check](P19f2-E7S26.forest.json.gz) duplicates part of the saturated `v₇=2` branch and does not add coverage. `--only 2` replays the complete join.

## t=1 with 5 present and 3 absent

The separate [receiver-price proof](../T1Only3/ReceiverPrice.py) covers all `t=1` support branches and proves `v(3262949)≤28` and `v(16842464147039939)≤14`. Both bases are compulsory from `σ(Q)=2·3262949·16842464147039939`; the fixed Euler row `Q¹` makes both exponents positive and even. For `3∤N,5|N`, all seven exponents `2,4,6,8,10,12,14` of the second receiver are independently checked by [the capped proof replayer](../T1Only3/Replay.py) against [2](only5-2.json.gz), [4](only5-4.json.gz), [6](only5-6.json.gz), [8](only5-8.json.gz), [10](only5-10.json.gz), [12](only5-12.json.gz), and [14](only5-14.json.gz). The row cap is checked by receiver pricing before it enters either integer forest recurrence; it is not a search-budget truncation. This exhausts the whole `3∤N,5|N` support branch, not the other `t=1` support branches.

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/T1Only3/Replay.py --branch only5
```

## Remaining `t=1` support and initial screen

The common V22 initial screen used `4 s / 600 nodes / depth 8 / trial 75000`, the same options and only `Q` on the large-prime allowlist for all seven fibers. Independent replay leaves every screen open (open leaf counts respectively `593,588,596,593,595,588,596`); the proof packets do not rely on those trees.

The [four-root, 1,757-edge forest](P19f1-P35.forest.json.gz) excludes simultaneous presence of `3` and `5` in `t=1`. Since `Q` occupies the Euler slot, both valuations are even. Minimum abundancy excludes `13` and `11`, so `σ(3²)=13` and `11|σ(3⁴)` force `v₃≥6`. The increased abundancy then excludes `31`; `σ(5²)=31` and `11|σ(5⁴)` force `v₅≥6`. The lower valuations imply 20 explicit small-prime bans and the forest closes the whole joint-support branch.

The [three-root, 1,680-edge forest](P19f1-N35S22.forest.json.gz) independently excludes exact exponent 22 of the larger receiver when neither `3` nor `5` occurs. This later became redundant with the universal receiver cap 14; it is retained as an independently checkable regression. The complete `t=1` cover additionally needs the only-3 and neither-3-nor-5 branches from the separate [capped replay campaign](../T1Only3/Replay.py). The [necessary-support checker](Necessary.py) records supplementary exact arithmetic; no threshold from it substitutes for forest replay.
