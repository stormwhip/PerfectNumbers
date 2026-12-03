# 2026-12-03 08:30 UTC+08:00 closeout

This research run did not prove the global `N > 10^2400` theorem. The [frozen ledger checker](CheckBaseline.py) still reports 3,039/3,072 closed shards, 33 open shards, 40 distinct open keys, 27 singleton shards, and 43 shard–key edges. Draft PR [#33](https://github.com/stormwhip/PerfectNumbers/pull/33) is unmerged; `main` and the separately owned `(11,6)` scope were not modified.

| Verified scope | Published result | Residual |
|---|---|---|
| `(31,268):f102`, Euler fifth-power layer | Complete layer excluded; only the linear Euler case remains in this fiber | [Strict `10^537` and million-band replay](LinearWide/Projected537Million.py): 22,193 doubly-positive coordinates in the documented overlay |
| `(19,30):f2.h10` | Fifteen of sixteen explicit pivot valuations excluded; the strict upper tail is also excluded | [Pivot valuation](Root1930/F2H10/Readme.md) `2` only. The second cell remains open; this is not a whole fiber or shard closure. |
| `(13,4)` | [71/122 first fibers closed](Root1304/Proof.md), including f136, f138 and f162 | 51 first fibers |
| `(3,6)` named Euler prefix, h102 and h108 | [Conditional Euler-exponent cap 157](Euler36161/Proof.md) | Both ordinary parent fibers remain open. |
| `(19,46).q10`, CHGN | [f10.h226](../CHGN2400/F10Roof226/Readme.md), [f12.h210](../CHGN2400/F12Roof/Readme.md), [f12.h208](../CHGN2400/F12Roof208/Readme.md), among the narrow exclusions | Exact scoped counts f4:124, f6:111, f10:109, f12:100, f16:87 |

A default snapshot passed 111/111 cold suites in 1,710.578 seconds. Later certificates were tested separately; this is not a claim of a full extended replay. The `10^536` pricing producer generated a candidate receipt (15 windows and 83,558,044 primary pairs). The independent run stopped at the fresh-mass comparison before the CRT stage: a live Python tuple was compared to a JSON list. The comparison has been corrected locally, but the full corrected run was not finished by closeout, so the candidate is not credited and the published cutoff remains `10^537`. A discovery-only `10^536` order scan completed 15 of 19 coordinates in its proposed short band and was canceled before a complete independent packet, so **none** of these coordinates is deducted. No `10^535` work was started. The α157 census remains incomplete: the completed h102 slice alone leaves 141 values, including q=5; nothing from that slice lowers the published exponent cap.
