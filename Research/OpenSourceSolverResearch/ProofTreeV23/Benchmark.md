# ProofTreeV23 pilot benchmark

The tested snapshot is the proof worktree based on `36722a75`; runner commands below execute from its root. Timings are single-run CPU seconds unless marked wall, not scaling claims. Raw contexts use the pinned V22 query generator and PR #36's remainder. Some V22 query IDs were open at the older scheduling snapshot but are historical regressions at current `main`; no count from that table alone is treated as novel. The legacy input `(7,18)` is excluded.

## Root rule comparison

```sh
python -I -S -B Research/OpenSourceSolverResearch/ProofTreeV23/Pilot.py --wide --compare-root --rough 500
```

On 1,085 scopes (including all 46 live P19 second cells), 1,049 V23 floors exceeded the **bare** `XD` bound. This does not measure improvement relative to V22's stronger numeric floor. Comparing exact terminal outcomes, the V22 `blocks` + direct tests closed 0, V23 closed 1, and 1,084 remained open for both (0.22 s and 0.23 s arithmetic CPU on Windows Python 3.11.9). The extra root cut was on the **already published** `(3,6)` pair `h=108,q=277,α=237`. It is a useful regression, not new proof credit. Its minimized witness needs only `277^237‖N` and `398581^108‖N`, with no bans.

```sh
python -I -S -B Research/OpenSourceSolverResearch/ProofTreeV23/Check.py \
  Research/OpenSourceSolverResearch/ProofTreeV23/RegressionQuery.json \
  Research/OpenSourceSolverResearch/ProofTreeV23/RegressionProof.json
python -I -S -B Research/OpenSourceSolverResearch/ProofTreeV23/Pilot.py \
  --wide --match 3x6.B2-108.q277.a237 --rough 500 --minimize
```

The 225-byte minimized certificate checks in one node. V23 does **not** replace a full V22 run: `(7,12),f=42,j=2,v_3=8,h=166` is open in these V23 budgets. Using the [documented V22 run](../../ProofTreeV22/Readme.md#L23-L33) with a fresh C++20/GMP build, it closed with 32 nodes, 471 bytes, 0.03 s search wall and 0.14 s independent replay wall on Ubuntu/WSL. V22 regression suite: 25/25 with the native engine.

## Learning ablation on actual scoped states

```sh
python -I -S -B Research/OpenSourceSolverResearch/ProofTreeV23/Pilot.py \
  --match 19x30.f18 --match 7x12.new7.42-2-8 --match 3x12.B \
  --rough 1000 --depth 3 --nodes 350 --minimize
```

| Mode, same 17 scopes | Closed | Nodes | Arithmetic calls | Search reuse hits | Cert bytes | Search CPU | Replay CPU |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain | 0 | 3,524 | 3,524 | 0 | 266,070 | 1.82 s | 0.178 s |
| Learning, no minimization (omit `--minimize`) | 0 | 3,524 | 3,524 | 0 | 266,070 | 3.01 s | 0.178 s |
| Minimized arithmetic clauses | 0 | 3,524 | 8,186 | 484 | 188,014 | 3.44 s | 0.160 s |

484 hits are repeated uses in the batch, not necessarily different keys or fewer search nodes. Certificate size improved by **29.3%**; discovery became slower (extra work for deletions and scanning the clause index). Peak RSS for the two-mode minimized invocation was 49,176 KiB; 6.61 s wall. In a 48-scope shallow run (all 46 live P19 second cells plus the two reference scopes; depth 2, 150 nodes/scope), no scope closed; working bounds did not cover the residual Euler/owner placements. Factoring or running the same plain search longer is not supported by these measurements alone. The search CLI leaves learning opt-in.

## Limitations and trials to prioritize

The kernel is a local size/abundance/name-capacity compiler, not a model of the **remaining** joint return budgets. A low floor does not distinguish mathematical feasibility from information loss. A higher root floor can be useful for scheduling, but the decisive tests are whole-domain closure and certificate replay. Prioritize fixed Euler support, then introduce exact sign-aware valuation rows and independently checked tails. Keep separate counters for whole keys, parent fibers, ordered support children, exact pairs, and individual arithmetic terminals. Use CPU for short bounded exact trials and proof verification; reserve general PB/MIP searches for models with a verified covering abstraction.
