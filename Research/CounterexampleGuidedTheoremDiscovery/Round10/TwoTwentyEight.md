# Assisted `(7,24):f=2:g=28`

Canonical root `(7,24)`, `19` absent, `N ≤ 10^2400`, first exact exponent `v_31280679788951(N)=2`, second `v_4272842480606632570224757(N)=28` only. This does not cover another second value, a complete first fiber, a key, or a shard.

[Round 9's mandatory-cofactor probe](../Round9/AssistTwoDeep.md#L5) found no factor for the 2286-bit composite. For this specific divisor sum the stripped small factor is exactly `59` (label `229` is forced by the earlier exact prefix, not by this particular output). On the verified quotient `σ(4272842480606632570224757^28)/59`, a further GMP-ECM run (65 s budget, up to 384 curves, B1=175000) returned no verified prime factor. No cofactor primality, squarefreeness, or complete factorization is assumed in what follows.

Instead split on forced `2551`. Its directly compatible domain has 63 exact exponents and the unconditional bare-size tail starts at 285. The exact arithmetic in [LowTwo](../Round6/LowTwo.py#L19-L47) rejects three of the 63, `{14,74,104}`, by strict abundance; the other exponents are handled by exact-root witness growth with fresh seeding from prior-round owner hints. Top 12 were strict in 20.4 s. The first lower pass left only `h=2,6` with floors 2184 and 2371. With alternative edge budgets `h=6` reached 2441, and `h=2` rose to 2388 then 2405. These are discovery floors, not proof thresholds.

All 63 compatible exponents are covered by **60 strict forests plus three arithmetic abundance contradictions**. Thus `g=28` is a complete second-value closure. Isolated combined cold replay finished in 150.12 s and returned `new_closed=[28]`, `remaining=[]`; see the [union receipt](TwoTwentyEightUnionReceipt.json). The [composer](TwoTwentyEightReplay.py) requires matched regenerated exact domains and disjoint independently cold-verified forests. Every forest independently validates forced roots, unique acyclic ownership, exact edge activation, and an identical exact integer lower bound strictly `>10^2400` in both recurrences. Packets embed all actually used ECPP chains; cold replay needs no third-party package, factoring tool, donor search or network. A duplicate-packet run was rejected.

| Packet | Cold forests | Minimum display floor | ECPP subjects | SHA-256 |
|---|---:|---:|---:|---|
| [Top](TwoTwentyEightPacket.json) | 12 | 2405 | 107 | `c9e6130d54bd47909fb4df23573e1212986d94b161f464b1a127ccc2c54484f2` |
| [Mid](TwoTwentyEightMidPacket.json) | 46 | 2400 | 505 | `45a4199c9dba7c7f04bc111137d2edb5fdd9f90484fcd60678f2f25af2f55210` |
| [Last](TwoTwentyEightLastPacket.json) | 2 | 2405 | 741 | `16f0420b64a93893a273160e325f2ca00dc39fc9651b4265aa43570c512855b4` |

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round10'
python -I -S -B "$d/TwoTwentyEightReplay.py"
```
