# Assisted `(7,24):f2:g18:h28`: full third-height exclusion

Scope: odd perfect `N≤10^2400`, `19∤N`, and exact rows `7^24`, `31280679788951^2`, `4272842480606632570224757^18`, `58395133^28`. This is the `h28` item in the [Round 10 f2:g18 residual](../Round10/TwoEighteen.md), not the f18:g6 `h28` branch. It excludes this entire third-height fibre, not the whole `g18`, first fibre, key, or shard.

| Axis | Unmasked compatible heights | Bare tail | Coverage |
|---|---:|---:|---|
| `2551` | 67 | 304 | 62 direct forests; arithmetic at `14,74,104,150`; `2` split below |
| `2801` under `2551^2` | 99 | 297 | 20 removed by authenticated ban of 5; arithmetic at `32,98`; 77 strict forests |

Both pivots are independently verified prime and compulsory. The 2551 height 150 arithmetic cut is an empty join with already compulsory `2801,4637,229`; exhaustion of the work budget is not a cut. Other arithmetic leaves use exact-prefix abundance or exact conflict. Under `2551^2`, exact output forces `3,13,79,2113`; the inherited arithmetic verifier proves `5∤N` by abundance, so the 2801 domain is rebuilt before and after this ban. Every forest must pass two independent integer implementations at a value strictly greater than `10^2400`. The 218-digit composite `Φ29(58395133)` remains compulsory output mass, not a prime label. Distinct bounded ECM runs at B1 `1.1–1.5M`, B2 `5–9B`, and p−1/p+1 at `12M/35B` found no factor; the [public factor lookup](https://factordb.com/index.php?id=1100000007783379819) had no proper factor either. Direct witness growth reached only floor 2115; closure comes from the exact split.

The [packet](EighteenTwentyEightPacket.json) uses 808 ECPP subjects. The [receipt](EighteenTwentyEightReceipt.json) records coverage and packet SHA-256 `f2183716309c3a72dbfe6e2774dc6ed41210d837b4604ca98d88ed3d65e43e6e`. [Exact arithmetic](EighteenTwentyEight.py) and the [cold replay](EighteenTwentyEightReplay.py) need no SymPy or solver. The [search](EighteenTwentyEightSearch.py) and [packer](EighteenTwentyEightPack.py) are optional discovery tools.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round11/EighteenTwentyEightReplay.py
```
