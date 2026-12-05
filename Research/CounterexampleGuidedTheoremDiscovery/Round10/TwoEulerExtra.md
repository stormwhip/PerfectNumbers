# Assisted exact `(7,24):f=2:g=1`, only `h=28` and `h=40`

Canonical root `(7,24)`, `19∤N`, `N≤10^2400`, `v_31280679788951=2`, `v_4272842480606632570224757=1`, and `h=v_18041773231`. The two scopes are disjoint from the other `TwoEuler` packets and this work neither changes those files nor claims their coverage. Neither complete `h` is closed; there is no new complete second value, first fiber, key or shard.

Direct witness growth improved the original floors 1710/1873 to 2077/2152 without strictness. GMP-ECM with B1 130000 and 30 seconds each found no factor of the remaining 924-/1357-bit mandatory cofactors respectively; no cofactor primality or squarefreeness is assumed. The best established compulsory fourth pivot was `563514557`, and screening exact descendants under it produced the following cold-verified residuals (`k=v_563514557`):

| `h` | Compatible fourth domain | Bare tail | Strict fourth closures | Residual `k` | Independent packets |
|---:|---:|---:|---:|---|---|
| 28 | 43 | 199 | 35 | `{2,4,6,12,18,22,28,40}` | [33 screen](TwoEulerExtraH28ScreenPacket.json), [2 retest](TwoEulerExtraH28ExtraPacket.json) |
| 40 | 37 | 171 | 31 | `{2,4,6,12,18,28}` | [30 screen](TwoEulerExtraH40ScreenPacket.json), [1 retest](TwoEulerExtraH40ExtraPacket.json) |

For `k=4` only, an independent fifth split on certified forced `1653068017625742905048883435335041` yielded 7 strict forests + 3 abundance exclusions out of 11 under [h28](TwoEulerExtraH28K4Packet.json), and 5 strict forests + 3 abundance exclusions out of 9 under [h40](TwoEulerExtraH40K4Packet.json). Their exact bare tails are 52 and 44. Both leave precisely fifth exponent `6`; focused direct trials there reached floors 2297/2317 without strictness. These 18 finer exclusions do not close either `k=4` and are not counted as fourth closures.

The combined `-I -S -B` run completed in 275.17 seconds and emitted the [union receipt](TwoEulerExtraUnionReceipt.json); a duplicate-packet test was rejected. The [producer](TwoEulerExtra.py) writes only scoped files. The [cold composer](TwoEulerExtraReplay.py) invokes the independent arithmetic/forest verifier, checks exact matching axes, rejects overlapping complete forest leaves, and retains exact unresolved sets instead of inferring a whole-branch closure. The initial six-per-branch Tail snapshots are superseded by Screen packets and excluded from composition. No PARI, SymPy, factor bank or network is used in cold replay.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round10'
python -I -S -B "$d/TwoEulerExtraReplay.py"
```

Suggested next targets are the shared `k=4,l=6` (one fifth cell each, still 83/103 decimal floor short), followed by `k=6` with known certified-candidate fifth pivot `23826177541587097412153696419` (domains 14/12; certification and proof not yet performed). The best one-branch direct retry is `h=28,k=40` at floor 2358.
