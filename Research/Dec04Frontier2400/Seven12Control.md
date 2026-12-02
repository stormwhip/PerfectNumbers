# (7,12) novel residual cells: shallow-search negative control

**VERIFIED_EXPERIMENT, no new coverage.** This experiment uses `7x12.new7` cells from the frozen V22 queue, not whole first fibers, and is separate from the published 59 exclusions. The source residual ledger is `Research/Dec02Frontier2400/SevenDomains/ResidualAfterOptional358.json` (LF-normalized SHA-256 `dd6fdc4e821cb38b375dcf608d048a84fb8b59ab90a875ced38b2ab36a18683c`). The queue skips prior V22 and historical proof identifications; it ranks each cell by the bit length of the quotient after paying the initial `X·D`, with query ID as tie-breaker. The first 45 were tested (first ID `7x12.new7.42-6-18.h82`, last `7x12.new7.42-6-12.h72`).

```sh
python -B Research/ProofTreeV22/RunCases.py --prefix 7x12.new7 --limit 45 \
  --engine .v22-local/ProofTreeV22 --output .v22-local/seven12-new-pass \
  --workers 4 --seconds 8 --nodes 40000 --depth 22 --trial 50000 \
  --road 5500 --mode all --blocks --adaptive --propagate --lte-supply \
  --joint-lte --lte-reserve-parity
```

All 45 independently verified tree outputs were `OPEN`: together 494,696 checked closed leaves and 177,031 open leaves. These counts are resource-dependent diagnostics, not disjoint proof obligations across all cells. No cells are subtracted from the frontier. The producer binary was a local C++20 build of the repository's V22 engine; time-limited reproduction can emit different valid trees. This is an experiment, not a proof packet, and does not archive the open tree outputs. One cell, `7x12.new7.42-2-20.h94`, reduced only to a single open state after 22 elementary abundance bans. In a separate donor-assisted run, the harvested hints exposed repeatable named factors of its exact output and of their successors; the [cold replay](Seven12Cells/Replay.py) closes this cell with 30 leaves. Replay checks all primality, divisibility, split coverage and pricing directly, without loading hints. This distinction matters: the zero-gain no-hints control does not exclude further closures with substantially better factor information.
