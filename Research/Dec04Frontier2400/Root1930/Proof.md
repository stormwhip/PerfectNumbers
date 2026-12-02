# Canonical (19,30) — exact residual V22 packet

**The singleton shard `P19_I00009` and its key remain open.** The first pivot is the certified prime `T=σ(19^30)=243270318891483838103593381595151809701`. We reuse the frozen offline ECPP chains for `T` and the `f=2` second pivot, replayed by stock V22; no probable-prime result enters the proof.

The first domain has 23 algebraically live heights (strict raw tail 62). The historical [first packet](../../Night2400/Fibers19x30.json.gz) excludes 19 whole fibers, leaving `f=1,2,12,18`. The three complete support-mask exclusions in the [historical review](../../Night2400/Receipts/Review19x30.md) are conditional; they do not remove another whole first fiber.

For the four remaining `f`, the respective compelled second pivots are `48837672001`, `1517447385988826624856071573502814124388188817307601190223067900871037679977`, `130027`, and `42409`. Their exact live second domains contain `53,11,70,80` cells, with raw tails `215,31,283,213`. Two finite enumeration implementations independently check Euler parity, oversupply, partial abundancy and exact integer size, then match the frozen indexing. The historical [FlashOvernight](../../FlashOvernight2400/Keys1930/Coverage.json) and [Dec02 growth](../../Dec02Frontier2400/NineteenDomains/GrowthProof.md) packets remove `37+23+12` disjoint cells, leaving `38/8/46/50` (142 total). Their JSON partitions are hash-pinned, with CRLF normalized for worktree portability. Those historical counts are not new progress.

The [cold replay](Replay.py) reconstructs each new exact V22 seed (`19^30`, `T^f`, and the respective second pivot to exact valuation `h`), verifies every leaf, and rejects duplicate credit against the pinned 142-cell complement. Stock V22 producer hints are never read by acceptance. [Receipt.jsonl](Receipt.jsonl) records 22 new checked cells and the exact residual `33/7/39/41` (120 total); the cold replay exited 0 in 36.798 seconds. Every whole-first search remained open; see the [focused-trial log](FocusedTrials.json). In particular the seven non-closed second cells beneath `f=2` include `h=8`: the deeper 85,000-node candidate still had 148 unresolved leaves. That is a diagnostic, not a certificate or proof that the cell is possible.

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/Replay.py
```

All four underlying historical commands were also cold-replayed separately with exit zero, as recorded in [HistoricalReplay.json](HistoricalReplay.json). The optional `--verify-historical-firsts` flag additionally cold replays the large frozen first packet. The ordinary run rederives its domain and verifies the packet hash, rather than repeating historical endpoint arithmetic each time. No support assumptions, divisibility lifting, shard closure, or cross-key extrapolation are used.
