# One-leaf descendant-factor cache pilot: `(19,30), f=18, h=34`

**One stock OPEN leaf now closes by size; the exact second cell, first fiber and key remain open.** C supplied its current `F18_34.v22` and reserved this leaf for E; A/B were not searched. The [frozen parent](Pilot34Parent.v22.gz) is C's 34,739-node stock tree (13,002 closed, 174 open before graft). Normalized SHA-256 `fc8b20dabafe5ace86ffc0f666314e7d55bba203c092f5edf65bc2b912939609`; gzip SHA-256 `05a623fb4d63bdec3d34e243b949de486ced35e332210905d7b594fbfd388342` (103,883 bytes, mtime zero, neutral OS byte).

## Cheap cache step and control

Start from checked open states, not original root seeds. Extract numeric labels from the existing paired worktree's `pairedlead/{rows,db}/*_*.json`, discard old discovery labels, and intersect with the exact forced remainder at the actual leaves. Only admit MR64-proved primes (or future large labels with cold-verifiable ECPP). For ranking, compare stock size bounds using the old sieve and hints versus the same list plus the matched labels; prefer a strict crossing of `10^2400` rather than highest treatment bound alone. Of 174 verified open states, 56 matched at least one label absent from the older flat hint list and base registry before filtering out what the old trial sieve already detects. This is a cache-coverage measurement, not a closure count.

The selected leaf is tree line **34574** (zero-based callback row 34573), depth **11**. Its [exact seed](Pilot34.seed) includes an exact *descendant*, `34695907^4`, whose cached row factors are

```
sigma(34695907^4) = 11 · 101 · 191 · 346721 · 4309650731 · 4570285651.
```

The last three prime labels exceed the 75,000 trial cutoff and were absent from the historical `F18_34.hints`. The local cache file was `pairedlead/rows/34695907_4.json`; the installed certificate does not trust it. At the same one-node/depth-zero, one-second configuration (`--nodes 1 --depth 0 --seconds 1 --trial 75000`, old large candidate list), the stock engine with old hints returned OPEN (1 original hint hit); with the exact state's matched labels appended it returned `size` (4 hint hits, three new). The respective forced-size floors were 2,399 and 2,424. A smaller standalone [certificate](Pilot34.v22) retains ten named mandatory primes and proves a strict bound above `10^2400` even after deleting all other selected labels. Dropping any of the three descendant labels from *that small certificate* invalidates its size witness. An earlier calibration leaf already closed with the old hints and was not grafted or counted.

The practical improvement is to look up cached factors of newly exact descendant rows and test them against the current `D` before increasing trial limits, rebuilding a root tree, or attempting ECM. The single pilot used only 1-node exact-child runs, not a new production search.

## Offline acceptance

```text
python -I -S -B Research/P19I00009/E/Pilot34.py
```

[The checker](Pilot34.py) proves the known descendant row factorization, validates all used labels and the standalone terminal with stock arithmetic, replays the pinned parent from the original three-row seed, verifies that the selected OPEN state (including present and absent primes) is exactly the standalone seed, and replaces only that open row. The resulting parent cold-replayed as **13,003 closed / 173 open**, SHA-256 `26af7d414374add407fb8e77e820c3fe0f2c6e8c1d3b5f7442d935950d15f41b`. Use `--output .v22-local/Pilot34-grafted.v22` to retain the regenerated full tree or `--leaf-only` for independent scoped terminal verification. No external cache, executable, or network is needed for acceptance.
