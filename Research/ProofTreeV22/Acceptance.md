# Acceptance and independent checks

The proof horizon is `N <= 10^2400`. The immutable frontier baseline is `c79c37c21dc996ef141868e64eeb5f110ba3c55bb`; every checked scope is reconstructed from checked exact hypotheses, not from an aggregate ledger claim. The three reserved keys `(11,16)`, `(11,6)`, `(19,30)` are excluded from V22 campaigns.

## Build and cold replay

Run on Linux or Windows WSL from the repository root, with Python 3.11+ and GMP development headers. The proof checker does not import discovery libraries.

```sh
mkdir -p .v22-local
c++ -std=c++20 -O2 -Wall -Wextra -Werror Sources/Cpp/ProofTreeV22.cpp -lgmpxx -lgmp -o .v22-local/ProofTreeV22
python3 -I -S -B Research/ProofTreeV22/TestV22.py --engine .v22-local/ProofTreeV22
python3 -I -S -B Research/ProofTreeV22/Recheck.py
python3 -I -S -B Research/ProofTreeV22/RoadBChildren.py
python3 -I -S -B -X int_max_str_digits=0 Research/ProofTreeV22/Euler36Lower.py
python3 -I -S -B -X int_max_str_digits=0 Research/ProofTreeV22/Origin31.py
```

The [CI workflow](../../.github/workflows/ProofTreeV22.yml) also checks C++ regeneration on representative automatically discovered and explicit kernel witnesses. The four first-fiber proofs and the two lattice proofs are independently checked specialist archives, not generic C++ rediscovery claims. Prime hints do not enter the verifier's trust boundary. Historical dependencies: the q10 prime has an offline ECPP certificate; the two `(3,6)` high-height ceilings use historical slice coverage; the `(31,268)` fifth-power exclusions use a pinned one-eighth ordinary reserve. The latter is reconstructed via historical arithmetic and checked dependencies by the scoped replay. None of these dependencies is an undocumented probable-prime flag.

## Coverage checks

See [the ledger](Results.json) and [the historical overlap projection](Overlap.py). In the frozen run, 219 proof trees replayed in 322.34 CPU seconds and 67,432 KiB peak RSS; 25 Python/C++ tests passed. The separately scoped nine ordered B-child proofs replayed in 20.18 CPU seconds, both lower Euler packets in 7.58 CPU seconds, and the three fifth-power windows, multi-owner increments and near cases in 33.71 CPU seconds. These numbers are host observations, not timeout guarantees. Full cells, first fibers, ordered support branches, and exact Euler pairs are different units; do not add them to report a number of closed shards. Partial `OPEN` trees are useful search state but not new exact-cell exclusions.

For campaigns and reproducible comparisons, see [operation guidance](Operations.md) and [measured controls](Benchmark.md). The common 3-second nine-input experiment does not establish a general advantage over V21; selected same-information V22 ablations do prove effects of individual rules. The original V21 adapter's heuristic closure status is diagnostic, not independently certified.
