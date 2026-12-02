# ProofTreeV22

V22 searches exact odd-perfect-number states and writes a proof tree that a separate Python checker can replay. The checker either proves that the supplied domain contains no odd perfect `N ≤ 10^digits`, reports an incomplete tree as `OPEN`, or rejects it as invalid. An `OPEN` result says nothing about existence. Restricted domains do not close their parents by themselves.

V22 independently proves 59 exact conditional cells of `(7,12)`, 100 of the `(19,46),v_q=10` grid, and four new complete first fibers: [`(11,4):f214`](Fiber214.py), [`(11,4):f212`](Fiber212.py), [`(11,4):f210`](Fiber210.py), and [`(13,4):f172`](Fiber172.py). It also re-proves 37 complete first fibers that an earlier snapshot listed as open. The 37 earlier first-fiber reproofs duplicate published proofs from a different ledger horizon; they are kept as reproducible regression witnesses and are not counted as new exclusions. See [the scope comparison](Overlap.py). The `h156` cells close at the root by joint cyclotomic valuation pricing, including all Euler cases. The first fibers use a separate exact Euler-return inequality. See [results](Results.json), [proof rules](Proof.md), and [benchmarks](Benchmark.md). The primary baseline is [the pinned December 2 frontier](../../StudyDec02/OpenFrontier.json). No full key or shard is claimed.

[Residual Euler subcases](ResidualEuler.md) describes separately scoped gains on `(3,6)`, `(11,4)`, and `(31,268)`; Euler-pair exclusions are not full-cell or first-fiber closures. The [ordered B child replay](RoadBChildren.py) closes nine complete support branches of `(3,12):B`; the other 13 remain open.

## Build and replay

See [acceptance checks](Acceptance.md) for the cold-replay sequence and audited novelty boundaries.

From the repository root on Linux or WSL (C++20, GMP development headers, Python 3.10+):

```sh
mkdir -p .v22-local
c++ -std=c++20 -O2 -Wall -Wextra Sources/Cpp/ProofTreeV22.cpp \
    -lgmpxx -lgmp -o .v22-local/ProofTreeV22
python3 -I -S -B Research/ProofTreeV22/TestV22.py --engine .v22-local/ProofTreeV22
python3 -I -S -B Research/ProofTreeV22/Recheck.py
```

A short reproducible search on the now-proved `h=166` cell:

```sh
python3 -I -S -B Research/ProofTreeV22/Frontier.py seed 7x12.new7.42-2-8.h166 \
    > .v22-local/seed.txt
.v22-local/ProofTreeV22 .v22-local/seed.txt .v22-local/tree.txt \
    --nodes 12000 --depth 9 --seconds 3 --trial 20000 --road 200 \
    --price --forest 24 --knapsack 2500 --supply
python3 -I -S -B Research/ProofTreeV22/Verify.py \
    .v22-local/seed.txt .v22-local/tree.txt
```

The search's exit code `0` means only its own tree is closed, `3` means it left open work, and `2` denotes invalid input or IO failure. Independently check the output in either case. The verifier prints `PROVED` or `OPEN` (valid result, exit `0`), or `INVALID` (exit `1`). Add `--summary` for exact open obligations and file offsets. On Windows PowerShell 5, avoid native `>` for ASCII seed or JSON outputs; pipe to `Set-Content -Encoding ascii` or use WSL.

[History](History.py) optionally cold-replays an allowlisted historical first-fiber packet in an isolated Python process, pinning its code and data dependencies. For example it replays `(11,4), v_3221=105` at `10^2400` with canonical bans `7,19` via `--packet 11x4-fast`. This is a replayed historical result, not a new V22 exclusion; the adapter does not use aggregate historical coverage as proof.

## Queue and resume

- List eligible work: `python3 -I -S -B Research/ProofTreeV22/Frontier.py list --supported --prefix 7x12`.
- Rank scopes cheaply via `python3 -I -S -B Research/ProofTreeV22/Sweep.py --prefix 7x12 --limit 20`. It skips already verified scopes. [RunCases](RunCases.py) passes the same ranked list directly to [Run](Run.py), with `--plan-only` to show it first.
- Run a bounded set with the independent replay driver. Start with `--workers 2`, `--nodes 20000`, `--seconds 5`, `--trial 20000`, `--depth 20`, `--mode all --blocks`; lower worker count when the machine is busy. Raise trial to `200000` only for near-bound anonymous gaps. The driver has a hard 12-worker ceiling; C++ search uses one thread per query. `--adaptive` and `--propagate` are optional. `--joint 10000` attempts signed/positive joint cutoffs and `--euler 50000` tries finite return coverage. For large exact deficits, try `--joint-cyclo --lte-supply --joint-lte --lte-reserve-parity`; use explicit witness options for reproducible weight experiments. These flags are off by default and distinct from the original `all` benchmark.

```sh
python3 -I -S -B Research/ProofTreeV22/Run.py \
    --engine .v22-local/ProofTreeV22 --output .v22-local/run --mode all \
    --workers 2 --nodes 20000 --seconds 5 --trial 20000 \
    7x12.new7.42-2-6.h166 11x4.f228
# Use the same output and ID, optionally adjusting search options, to resume:
python3 -I -S -B Research/ProofTreeV22/Run.py \
    --engine .v22-local/ProofTreeV22 --output .v22-local/run --mode all \
    --nodes 30000 --seconds 5 --trial 200000 --resume-leaves 10 \
    7x12.new7.42-2-6.h166
```

The driver derives leaf hypotheses from the old proof's checked tree, replays each replacement separately, and rechecks the entire spliced tree against the original seed before publishing it. An ordinary run only reuses a tree for the same seed and engine/options/hint configuration; use a fresh output directory for a new comparison. Resume can use different settings for verified open leaves. An interrupted partial preorder stream is not imported. Forest hints are data, not proofs; use [FactorIndex](FactorIndex.py) for the exact sigma factor dependency index or [Harvest](Harvest.py) for selected verified historical hints. Generated files live in `.v22-local` (ignored by Git).

For `(19,46):q^10`, the first pivot is larger than 64 bits. Use the pinned historical chain, verified both on export and on load:

```sh
python3 -I -S -B Research/ProofTreeV22/BigPrime.py --historical-q46 \
    Research/Night2400/C11/DeepLeaves.json.gz --emit-registry > .v22-local/q46.json
python3 -I -S -B Research/ProofTreeV22/Run.py \
    --engine .v22-local/ProofTreeV22 --output .v22-local/q46-run \
    --registry .v22-local/q46.json --mode all 19x46.q10.f2.h10
```

`--prime-candidates` is a search-side allowlist only. Any large prime claimed by a cert is rejected unless an independent offline registry actually proves it. Never pass probable-prime labels as registry evidence. Relative to V21, V22 keeps the GMP factor-chain/roadblock design and node-partition strategy, but replaces the proof-facing floating-point decisions and representative exponent shortcuts with a checked exact-exponent tree. The original V21 and its historical data stay unchanged.
