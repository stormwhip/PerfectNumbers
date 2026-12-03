# h34: three whole open prefixes closed by one forced-owner split each

Scope: `(19^30,T^18,42409^34)`, `N ≤ 10^2400`, in the exact [Pilot34-grafted tree](Pilot34.md), SHA-256 `26af7d414374add407fb8e77e820c3fe0f2c6e8c1d3b5f7442d935950d15f41b`. The search did not alter C's tree or any other fiber. The h34 second cell, f18 first fiber and shard remain open.

The three pre-graft row offsets below are zero-based, including the header. Every row inherits the original three exact powers, plus the listed exact rows and inherited support conditions; no extra bans were introduced. The predicates in each row are jointly required.

| Parent row / depth | Additional exact rows | Required / banned primes | Forced owner and all admissible heights | Checked outcomes |
|---|---|---|---|---|
| 34628 / 9 | `2890091^22, 34695907^4, 1349274194381^2, 1606552833817814419^6` | `3` required; `5,7,17,23` banned | `12611`: even 2–26 | 7 conflict, 6 size |
| 34601 / 10 | `2890091^2, 34695907^4, 3801833809^16, 1349274194381^2, 1606552833817814419^6` | `3` required; `5,7,17,23` banned | `13299301`: `{1,2,4,5,6,8,9,10}` | 3 conflict, 5 size |
| 34705 / 4 | `1349274194381^25` | `3` required; `5,7` banned | `8019079`: even 2–12 | 6 size |

The parent has **13,003 closed / 173 open** terminals. This batch closes **three** previously open whole prefixes with 27 new stock terminal proofs (17 size and 10 conflict), resulting in **13,030 closed / 170 open**. The 27 are not 27 previously open prefixes. The complement is precisely the 170 original open states other than these three authenticated rows. The [compressed complement](H34Open170.json.gz) contains each exact remaining seed with its new preorder coordinate; the checker regenerates it byte-for-byte after decompression (SHA-256 `84c1b9de1c15f11f4e127cb05f01162395dd62eaa0ef69a08b01991b6fe0975b`). The graft SHA-256 is `f78b596f17a67aa5a2fd72cf3702e023a628886e6b2b3fd4778d1d828625e0a5`. The [certificate](H34Owners.json) requires no new ECPP chains.

## Bounded selection and cold replay

One bounded analytical job reconstructed the 173 open states. It tried up to six forced owners per state, limiting each to at most 18 admissible children, and checked 1,092 exact child states. Child tests were stock conflict, exact abundancy, raw size, or strict size after a certified mandatory-prime top-up. In the last test the ordinary cost adds one positive power for each odd incoming multiplicity rounded up to an even valuation; unoccupied Euler status receives the stock maximum admissible single discount. Each certificate uses a strict inequality, not a rounded decimal comparison. The job also observed direct candidate terminals and other possible splits; they were not grafted or credited. No V22 producer run was necessary.

```text
python -I -S -B Research/P19I00009/E/H34Owners.py
python -I -S -B Research/P19I00009/E/H34Owners.py --frontier .v22-local/H34Open170.json
```

[The checker](H34Owners.py) reconstitutes the pinned 173-open parent, authenticates the exact state of each selected leaf, reconstructs the entire admissible height set and strict raw tail via the stock split, verifies the small trees, then cold-replays the complete graft. The cache and C++ engine are not required.
