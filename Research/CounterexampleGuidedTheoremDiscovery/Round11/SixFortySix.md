# Assisted `(7,24):f18:g6:h46` exact split

Scope: odd perfect `N≤10^2400`, `19∤N`, and exact rows `7^24`, `31280679788951^18`, `1459180622460730357595416187071631^6`, `129641^46`. This is the `h46` item in the [Round 10 g6 residual](../Round10/EighteenSixScreen.md). Nothing here claims all of `g6`, the first fibre, the key, or a shard.

The root output `σ(129641^46)` forces `1223`. The remaining 233-digit composite is retained as compulsory mass without a claim of primality. Bounded ECM runs with explicit stage bounds up to `1250000,7000000000`, and p−1 with order-47 preload, found no factor. The [public factor lookup](https://factordb.com/index.php?id=1100000001073701903) listed no proper factor. Instead the proof splits at the known smaller compulsory factors:

| Scope | Pivot | Compatible heights | Bare tail |
|---|---:|---:|---:|
| `h46` | `1223` | 56 | 344 |
| `1223^4` | `8920462211` | 26 | 106 |
| `1223^4·8920462211^2` | `12978571531501` | 26 | 78 |

The first two axes together have 80 strict forest leaves; the deepest axis has 24 strict forests and 2 independently replayed arithmetic leaves at heights 14 and 29. The verifier reconstructs the exact domains from authenticated prefixes, verifies every pivot by primality and divisibility, rederives inherited absences, and checks each forest bound with two independent integer routines. A decimal floor of 2400 can still be strict; all comparisons use the exact integer `10^2400`.

The [packet](SixFortySixPacket.json) has 594 ECPP subjects, all used, and SHA-256 `5bea19bdbfc4be92e8af5d63715489646dc303cc49dbccbde1ba803501926028`. See [cold replay](SixFortySixReplay.py) and [receipt](SixFortySixReceipt.json). The [search driver](SixFortySixSearch.py) and [packer](SixFortySixPack.py) are optional discovery tools, not cold dependencies.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round11/SixFortySixReplay.py
```
