# P19_I00009 A — exact `f=2,h=6`

**OPEN. Two new exact descendants, no whole triple or cell closure.** Starting from the [paired complement](../../Dec04Frontier2400/PairedSnapshot.md), the fully checked [packet](Closed.json.gz) excludes `v137=46,48` for anchor height 16 and secondary `187304926621^16`. The surviving `v137` in that triple is **`{6,10,36,40,42}`**. At `187304926621^18` it remains **`{4,6,10}`**. Both original triples remain open. No count changes at anchor heights 22 or 2, so the original complement is still exactly 23 triples.

| Triple / exact child | Closed leaves | Open leaves | SHA-256 of normalized proof text |
|---|---:|---:|---|
| `16 / 187304926621^16 / v137=46` | 1 | 0 | `132e2c253977a011dcf5d65cdcf7961c476eb3aa3badbe23e162e635afcbd82e` |
| `16 / 187304926621^16 / v137=48` | 56 | 0 | `598d0975d7aa69c585800169bbaeb20b7a784681af2cb091ce23f8c6c63da419` |

[Scope.py](Scope.py) reconstructs the exact seeds and checks these are named open positions in the [previous partial packets and six replacements](../../Dec04Frontier2400/Root1930/Paired/ColdSupplement.json). [Replay.py](Replay.py) validates the inherited local exclusion of 5 using the [exact abundance theorem](../../Dec04Frontier2400/Root1930/LeadCells/H6LocalBans.py), and applies a separate condition for 7 only where the exact output already makes `v3(N)≥4`. The two promoted seeds use only `ban 5`; any additional exclusions in the proof text are verified as native V22 nodes. New primality is checked by the stock `BigPrime.PrimeRegistry`; no ECM, PARI, historical worktree, or production hint is read in the cold command:

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/A/Replay.py
```

## Search and accounting

A locally compiled C++ V22 engine ran exact seeds in anchor order 16, 22, 2. The stock pass (8,500 nodes / 9 s per seed) and the historical-hint pass (36,000 nodes / 27 s) each examined all 31 states (10 anchor-16 children plus 7 and 14 original triples). Neither pass produced a zero-open root; the smallest historical results at `22/16` and `2/10` were 43 and 32 open leaves, respectively. [Historical.py](Historical.py) is optional and reads only disposable prior search hints; previous statuses have no effect on acceptance.

[ECM discovery](Factor137.sh) on the exact sigma blocks and [ECPP export](Promote137.py) uncovered two factors that made the short `46` forest practical, and the complete `49`-length block factorization made `48` close. For `48`, the full exact output consists of `8933`, `745603139`, `152451808700493611`, `48577459158448464973` and `74592720028925948294624190608903779259095979579427281`. The last two are prime-chain checked in cold replay when used. `v137=40` has known complete output factorization, but the explicit long-factor split still leaves its exact valuation 1 open; valuation 2 closed in production only and is not credited here. Additional bounded [forced-prime split discovery](Split.py) had producer-closed subleaves at anchor22/2, but those original tuples remain open and this packet claims none of those subleaves.
