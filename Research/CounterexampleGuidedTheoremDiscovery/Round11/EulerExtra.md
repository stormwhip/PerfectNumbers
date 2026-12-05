# Round11 assisted `(7,24):f2:g1:h28,h40`

Only `h=v_18041773231(N)∈{28,40}` for `N≤10^2400`, canonical `(7,24)`, `19∤N`, `v_31280679788951=2` and `v_4272842480606632570224757=1`. No other third value, second value, whole first fiber, key or shard is claimed. This continues [Round10's pinned disjoint residuals](../Round10/TwoEulerExtraUnionReceipt.json).

The shared bottleneck `k=v_563514557=4`, `l=v_1653068017625742905048883435335041=6` fell after bounded GMP-ECM found the 23-digit prime `61586003060665464734207` dividing the latter exact divisor sum. The `h28` run found it within its 28 s tier; the parallel `h40` factoring run had no hit, but integer divisibility in the shared output forces it for both. Complete regenerated domains are 12/10 respectively, bare tails 59/48; all 22 sixth leaves cold proved after only one near-margin retry. The minimum direct discovery floors were 2402/2409; proof checks exact integers, not decimal floors. This closes `k4` in both branches when composed with the matching Round10 K4 evidence.

## Complete `h=40` evidence

The inherited exact fourth domain has 37 values (bare tail 171), with 31 previously closed. Composing the nine disjoint packets from original bytes under `-I -S -B` took 413.77 s and returned `third_closed=[40]`, `remaining=[]` in the [cold union receipt](EulerExtraH40UnionReceipt.json). New evidence for all six former residuals:

| `k` | New evidence | Exact width / bare tail |
|---:|---|---:|
| 2 | [packet](EulerExtraH40K2L0P61971197179Packet.json) | 34 / 137 |
| 4 | [the only old fifth residual](EulerExtraH40K4L6P61586003060665464734207Packet.json), plus [old K4](../Round10/TwoEulerExtraH40K4Packet.json) | sixth 10 / 48 |
| 6 | [packet](EulerExtraH40K6L0P23826177541587097412153696419Packet.json) | 12 / 50 |
| 12 | [packet](EulerExtraH40K12L0P66041Packet.json) | 59 / 268 |
| 18 | [packet](EulerExtraH40K18L0P2551Packet.json) | 76 / 347 |
| 28 | [direct forest](EulerExtraH40K28L0P0Packet.json) | strict floor 2411 |

## Complete `h=28` evidence

Independent cold packets for complete `k=2,6,22,28,40`, and the remaining `k4:l6` axis, reduced the eight original residual fourth values to `k=12,18`. At `k28`, a prime from ECM on the shared `σ(563514557^28)` output (`226214462173211125383491`) gave an 11-value exact domain (bare tail 55). Under `k12` and `k18`, disjoint subpackets cover all 49 and 45 exact values of `v_8665897`, with bare tails 222 and 207. The final `k18:v_8665897=10` fell after 65.44 s of global donor-seeded witness growth, reaching discovery floor 2405; its [independent packet](EulerExtraH28K18L0P8665897FinalPacket.json) cold-verifies the exact strict bound (9 roots, 5734 edges; SHA-256 `ea51e3aef3a821a9f767d2670d64363b25df5ff8af4958f47ac9c5658d330108`). The resulting third fiber covers all 43 compatible fourth values and its bare tail 199. The 16-packet isolated original-byte composition completed in 820.46 s and returned `third_closed=[28]`, `remaining=[]`; see the [cold union receipt](EulerExtraH28UnionReceipt.json).

The [composer](EulerExtraReplay.py) independently cold-verifies the selected packets, matches every split's regenerated exact domain and bare tail, rejects duplicate hashes and overlapping exact forest leaves, then takes the exact residual. Each packet is checked by the inherited independent integer recurrences, deterministic 64-bit primality and its own offline ECPP chains. No discovery tool is required for verification.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round11'
python -I -S -B "$d/EulerExtraReplay.py"
```
