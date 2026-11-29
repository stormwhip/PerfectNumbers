# Final verification receipt, 2026-11-29 21:57 UTC+08

| Exact key | Historical result | New result (distinct exact cells) | After overlay |
|---|---|---|---|
| 19,358 | 877/968 excluded | 46 + 43 + 1 = **90** | **967/968**, only `(i,j)=(2,2)` open |
| 7,486 | 905/1517 excluded | 3 ordinary + 65 joint = **68** | **973/1517**, 544 open |

Neither entire canonical root key nor any additional shard is closed. The exact sorted 544-cell projection and all six surviving nested prefixes in the sole 19-cell are in [the ledger](Ledger.json). In that cell `z=8584856467150423` now has only `v_z(N)=2 or 12`, out of 22 formerly viable even exponents 2–44. Under those two values, three precise parent paths leave respectively two, one and three exact children. These are six **conditional deep branches**, not six different parent cells. Nothing about a failure to factor a composite is counted as a proof.

**Stock replay.** Run [VerifyAll](VerifyAll.py) with no selection flags as [documented](Review.md). It pins four compressed SHA-256s and exact parent and descendant remainder lists and rejects six deliberate corruptions (unforced root, duplicate root, illegal split, missing split child, inadequate forest, invalid ECPP). All four packet stages have independently completed exact replay: first 46 ordinary cells, 292 chains; next 43 (41 ordinary and 2 joint), 928 chains; [final nested packet](GridTips.json.gz) 422 ordinary leaves and 33 splits, 415 chains, one more complete cell; second grid 3 ordinary plus 65 shared-cubic cells, 43 chains. The initial unified cold command validated both historical baselines and the first three packets, exited 0; a second standalone cold command validated the final nested packet, exited 0. The no-argument entry point now invokes both stages; a fresh single-process-tree run of the final combined entry point was not repeated in this timebox. Every accepted ordinary tree was recomputed by both exact integer implementations. See [proof](Review.md) for tariff and reservation accounting.

| Artifact | Compressed SHA-256 |
|---|---|
|[Plain](Plain.json.gz)|`9edb338881b36ef9eb7fca9e5aea29a0537390aa25a00f44a33427e72ff67fb5`|
|[Grid19](Grid19.json.gz)|`8e22fb66e7e417459bc589ebada6965667ca1bd84da04f9b606aa894aec4f62d`|
|[Grid7](Grid7.json.gz)|`63f13040d23a4087fa88f04656680d4ddf95aa94a4c7a83eb178d324d06c9e8b`|
|[GridTips](GridTips.json.gz)|`f2f0aad83fba3fc9a83fad1892b96a95f5de5454cbf9e560c6b9cf4be8fb18fc`|

The discovery pass recovered a useful 39-digit prime divisor `324645287203809159386654709300291800177` of `sigma(8584856467150423^12)` and split the 48-digit residual in `sigma(1491133067^6)` into `3095000567 × 159341045753 × 334289701700719496912918249`. Their actual uses are checked on the true fixed prefix, not trusted from the discovery tools.
