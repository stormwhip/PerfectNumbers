# Limits of the V21 diagnostic baseline

The search lineage is Ochem–Rao → V21 → V22. The V21 executable already implements recursive first-present circular splitting, weak and stronger anonymous abundance estimates, overlap-aware size accounting, and heuristic fractional knapsack. V22 does not claim to invent those algorithms. It makes proof-facing inequalities exact, covers all exact exponent choices, and gives the cold verifier enough information to derive state and sibling coverage.

One implementation-sensitive example: choosing a single affordable Euler proxy and removing its *ordinary* item is not in general a relaxation. In a support universe allowing 5 and 17, a completion may use `5²` and `17¹`; selecting a proxy for 5 cannot discard the ordinary-5 option. V22's fractional bound retains every ordinary row and adds at most one free Euler abundance upper. The resulting bound may be weaker on some inputs and can need a bigger cutoff; it is independently valid.

There are three distinct measurements:

1. Same complete seed and independent proof acceptance. V21 diagnostics do not produce compatible proof objects, so the old closed result cannot appear as a verified exclusion count. A deterministic proof object or a separate replay of the V21 proof logic would need to be added before claiming that speedup.
2. Same verified bounded cut and candidate-set size, where the old candidate set may be compared only after a separate rigorous derivation. The archived proof scripts' input-derived floors and deficits were not independently bound to the seed.
3. Same initial state, different operators and fixed time/node caps. V22's ablation is reproducible, but counts of differently partitioned descendant leaves are not comparable proofs of more integers or more complete cells.

See [measured comparisons](Benchmark.md) and [the adapter](LegacyProbe.cpp). This diagnostic note does not revise historical V21 or other accepted arithmetic proofs.