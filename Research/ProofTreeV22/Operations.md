# Running bounded proof campaigns

Build and smoke-test from the isolated repository root using [the build instructions](Readme.md). The engine is single-threaded per query; impose a small worker cap in [Run](Run.py) or [RunCases](RunCases.py). With the current evidence prioritize by exact `B/(XD)`, not a floating size gap, and require an independently verified `PROVED` tree before changing a ledger.

## First pass

* Normal starting settings: two workers, 4–8 search seconds, 16,000–30,000 nodes, depth 17–21, trial 20,000. Enable cheap block/propagation first. Enable large joint pricing on exact high-deficit queries; the remaining search receives only the unused time budget. Use the default of one trial for the expensive joint/extended operator per search.
* Record the frozen executable digest, query and option digests, wall/CPU, peak RSS, completed scopes, and certificate bytes. Do not treat a bounded timeout, open tree node count, or a candidate profile as a mathematical result.
* Example of the first ten live q10 cells, using the existing offline ECPP chain:

```sh
python3 -I -S -B Research/ProofTreeV22/BigPrime.py \
  --historical-q46 Research/Night2400/C11/DeepLeaves.json.gz --emit-registry \
  > .v22-local/q46.json
python3 -I -S -B Research/ProofTreeV22/RunCases.py --prefix 19x46.q10 --limit 10 \
  --registry .v22-local/q46.json --engine .v22-local/ProofTreeV22 \
  --output .v22-local/q10-run --workers 2 --seconds 6 --nodes 22000 --depth 19 \
  --trial 20000 --road 5000 --mode all --blocks --adaptive --propagate \
  --lte-supply --joint-lte --lte-reserve-parity
```

`--lte-reserve-split R` is a more expensive opt-in for vacant Euler. It independently strips proved divisors discovered by a complete trial scan through 1,000,000 and by any checked matching hints; `R` is the completion horizon for the post-split remainder, not a claim of roughness. Start at `1000000` on selected tight queries. Search can return OPEN with no matching hint; the certificate contains the names, and replay never needs the hint bank.

The `(3,12):B` signature has an exact ordered road. `--road-reduced-three 89` on query `3x12.B` is a reproducible C++ partition; start with at least 17 nodes to preserve all 16 children. It does not use the additional Python receiver-cost transfer. To reproduce all nine independently closed branches and list the 13 still open, run [RoadBChildren](RoadBChildren.py). `--reduced-three` tests the C++ terminal on the same pinned signature.

## Improve or resume

Sample a few stalled leaves per scope before raising time everywhere. Use the factor index or cyclotomic ledger to identify the actual operator opportunity. Trial 200,000 may help the near-bound parity cases; `--rough-blocks` carries a more expensive deterministic sieve and should not be used indiscriminately. Automatic weights are deliberately limited and may fail where a proof with an explicit witness succeeds. Before factoring, use [FactorIndex](FactorIndex.py) with `--rank-residuals` and tagged exact seeds to rank unresolved integers by number of affected scopes; bit length is only a cost proxy, not an ECM time prediction. Before a new ablation, use a distinct output directory so an earlier success cannot be mistaken for output from the new settings.

Pass `--resume-leaves 16 --resume-order headroom` in a staged rerun to take tight leaves first; `dfs` preserves tree order. `--resume-seconds 60` stops starting new leaf jobs after a soft per-query budget (the current job and replay can finish). The launcher replays the old tree from the original scoped seed, checks replacement leaves individually against the remaining depth, rejects a splice that would exceed the serialized-byte or heavy-operator cap, and rechecks a changed tree in full before updating it. Once standalone LTE supply uses its full parent cap, `--resume-lte-fallback` suppresses just that rule on subsequent child searches, preserving joint LTE and the original tree. New leaf configurations and phase timing are recorded separately. The driver streams checked opens into a fixed-size selection queue, rather than retaining the entire frontier. A valid previously published tree above the open-member collection limit can still resume; any patch must not grow an already over-limit member count. If a wall timeout interrupts an engine output, leave its old proof in place. Keep the frontier import immutable and increment only disjoint complete scopes. [Recheck](Recheck.py) includes a later-ledger duplicate report: a historical overlap is a regression proof, not new coverage.

Use `nice` on Linux/WSL, inspect real host CPU pressure, and reduce worker count instead of consuming a fixed thread quota. For sustained work use batches with written run boundaries; check real evidence throughput, peak memory, and CPU per complete scope before expanding. Automatic triage excludes the published first fibers from the later overlap table as scheduling metadata; explicit [Run](Run.py) still permits reproof of known cases for controlled experiments. Initial parallelism should stay well below the configured maximum 12. When all affordable emitter intervals or lattice windows are sparse but the generic C++ cap refuses, a digest-bound specialist receipt can be added to independent replay; establish coverage and primality afresh for its exact seed. Do not generalize the output of the four first-fiber or two lattice archives to untested states.