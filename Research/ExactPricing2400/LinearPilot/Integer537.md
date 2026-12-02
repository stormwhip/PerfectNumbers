# Strict Euler cutoff `q<10^537`

The [integer exact receipt](Budget147Q537Delta.json) closes all eight new disjoint gaps with 17,298,161 actual primary CRT pairs and zero full-filter survivors. The c7 gap accounts for 16,862,761 pairs. The maximum aggregate logical residue-list length is 18,843,264. Cold replay took 382.5 seconds excluding prerequisite replays. Normalized LF SHA-256: `b935943ec49a296398c107444eb8fb6acc9324ce2c617fed96ff90e83ae727d7`. This bounds the Euler base within the canonical fiber; it does not close an axis or root key.

[Integer537.py](Integer537.py) audits the pinned [fractional receipt](Budget147Q12e536Delta.json) and the full [Q538](Delta539.md) → [Q539](Delta540.md) → [Q540](PowerCutoff540.md) prerequisite chain. Replay the certificates in chronological order before counting any inherited interval. A receipt hash fixes checked arithmetic; it does not itself prove exclusions. The verifier reconstructs exact old key/power/orientation matches and takes the contiguous union of the aligned coverage. This retains earlier valid intervals even when a later census briefly tightened a key. Its complement in each current interval is an exact disjoint partition.

The exact [fresh K147 mass receipt](Budget147Q537Mass.json) at `Q=10^537` terminates with 3,713,915 nodes, maximum selected free prime 156,511, 15 simultaneous owners and 40,506 distinct-tail prunes. The same counts as the fractional proof follow from a fresh exact replay; the mass bound is not transferred downward by monotonicity. Normalized LF SHA-256: `3398ed1033eb8d13e2bed8722494cca6fe8030646cbd650699e27947328b6161`.

The historical C census is empty, and the corrected A census uses `K_A=floor(K R_C/R_A)` and closes only after all eight new gaps among ten A keys pass. The largest remaining c7 gap is `[171664095458798774752,195032209867186527263]`, adjacent to, not overlapping, the checked fractional prefix. It uses the same two explicit CRT groups with 18,843,264 aggregate entries. The verifier rejects any final gap above 100m actual primary pairs; the deterministic allocation must be planned within 20m aggregate logical list entries before the join (the c7 actual allocation is explicitly rechecked). No odd/roughness fallback and no higher-resource target are attempted.

```sh
python -I -S -B Research/ExactPricing2400/LinearPilot/Integer537.py --self-test
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Integer537.py --compare Research/ExactPricing2400/LinearPilot/Budget147Q537Delta.json
```
