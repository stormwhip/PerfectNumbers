# Open-source solver research / ProofTreeV23 pilot

Base: `36722a75b2e8566fa4fb1dd1658811d30315a7e8` (merged PR #36). This work does not touch the `(7,18)` research branch or claim `N>10^2400`. See the [baseline audit](BaselineAudit.md) for the distinction between the official ledger (3,040/3,072 shards, 39 open keys) and conditional frontiers.

**Current main after PR #37:** `(7,18)` / `P7_I00007` is closed; the [current ledger](../P7I00007/OpenFrontier.json) records 3,041/3,072 closed, 31 open shards and 38 keys. The baseline above remains the historical input to this research.

## Verified frontier increment

For `(3,12):B`, five ordered least-present support children **53, 59, 61, 67, 71** are newly excluded. The coverage is **14/22** including nine V22 children; the eight still open are `5,17,23,29,37,41,43,47`. These are entire ordered support children, not entire first fibers. New complete fibers, keys and shards: **0 / 0 / 0**. See the [directed receiver-cost proof and witnesses](Closure/Readme.md), [conditional ledger delta](Closure/Delta.json), and [independent scope audit](BaselineAudit.md).

## What to replay

- [ProofTreeV23 mathematical contract](ProofTreeV23/Proof.md): exact exponent domains with unknown support retained, gcd-free output accounting, and reusable arithmetic nogoods. The CLI accepts separately supplied query and certificate inputs.
- [V23 benchmarks](ProofTreeV23/Benchmark.md): numeric comparisons, limits and reproducible commands.
- [PB/SAT integration](PB-SAT.md): version-pinned upstream analysis, PBP/VeriPB test and standalone [CNF/LRAT example](PBSAT/Toy.py). The toy demonstrates guard reuse and is not a frontier result.
- [Exact and hybrid solvers](ExactAndHybrid.md): SCIP/VIPR, Glasgow and Pumpkin, with certificate-model binding and safe anonymous-tail requirements.
- [OPN software and literature](OPN.md) and [factorization/performance](NumberTheoryCompute.md): exact coverage audit, license boundaries, local CPU experiments and a proposed resource scheduler. Use factorization results only as independently checked positive evidence.

## Priority after the pilot

1. Complete the remaining least-present children on `(3,12):B`. Keep exact signed abundance/valuation constraints and the same ordered support partition. Try independently certified reduced-cost envelopes on the weakest sender/receiver combinations before increasing brute-force caps. A full B certificate would still need the other branches of the key.
2. For `P19_I00009`, keep the 46 whole second cells separate from the 17 original h6 triples. Reuse bounded CRT/complement cuts from PR #36 and prioritize explicit subwindows or high-price owners, not higher generic tree depth. For hard low-mass outer Euler cases consider finer certified source/cost tradeoffs; the gcd-free kernel rule alone does not constrain how the missing returns are supplied.
3. Prototype a real signed-budget PB or exact rational model on a fixed-Euler case, where the unknown tail can be bounded without selecting an Euler position. Independently reconstruct the finite columns and exterior envelope, bind the solver certificate to that model, and only then apply CEGAR. Measure the full CPU cost of discovering, minimizing, storing and replaying conflicts; make expensive minimization opt-in.
4. For work across multiple keys, register proof-bearing reusable valuations or checked factor atoms rather than raw solver-local clauses. Prioritize offline factor jobs by projected unique proof obligations, then measured CPU cost. Never turn timeouts or partial factorization metadata into proof premises.

The worktree does not update the shared ledger; eligibility to merge any conditional result is intentionally distinct from whole-key or whole-shard coverage.
