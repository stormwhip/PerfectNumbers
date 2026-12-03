# P19_I00009 A — exact `f=2,h=6`

**OPEN. Four new exact descendants, no whole triple or cell closure.** Starting from the [paired complement](../../Dec04Frontier2400/PairedSnapshot.md), the fully checked [packet](Closed.json.gz) excludes `v137=36,42,46,48` for anchor height 16 and secondary `187304926621^16`. The surviving `v137` in that triple, before independently supplied follow-ups, is **`{6,10,40}`**. At `187304926621^18` it remains **`{4,6,10}`**. Both original triples remain open. No count changes at anchor heights 22 or 2, so the original complement is still exactly 23 triples.

| Triple / exact child | Closed leaves | Open leaves | SHA-256 of normalized proof text |
|---|---:|---:|---|
| `16 / 187304926621^16 / v137=36` | 8 | 0 | `2966107b9e8c8c5ac54f29e571bf6323c72fd6648525943ea8e1383a9aaa6613` |
| `16 / 187304926621^16 / v137=42` | 1 | 0 | `c4ffcd9771afd013eb19d96557a327c5708102f6bf6068d89317eba72947e610` |
| `16 / 187304926621^16 / v137=46` | 1 | 0 | `132e2c253977a011dcf5d65cdcf7961c476eb3aa3badbe23e162e635afcbd82e` |
| `16 / 187304926621^16 / v137=48` | 56 | 0 | `598d0975d7aa69c585800169bbaeb20b7a784681af2cb091ce23f8c6c63da419` |

[Scope.py](Scope.py) reconstructs the exact seeds and checks these are named open positions in the [previous partial packets and six replacements](../../Dec04Frontier2400/Root1930/Paired/ColdSupplement.json). [Replay.py](Replay.py) validates the inherited local exclusion of 5 using the [exact abundance theorem](../../Dec04Frontier2400/Root1930/LeadCells/H6LocalBans.py), and applies a separate condition for 7 only where the exact output already makes `v3(N)≥4`. The promoted seeds use only `ban 5`; any additional exclusions in the proof text are verified as native V22 nodes. New primality is checked by the stock `BigPrime.PrimeRegistry`; no ECM, PARI, historical worktree, or production hint is read in the cold command:

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/A/Replay.py
```

## Search and accounting

A locally compiled C++ V22 engine ran exact seeds in anchor order 16, 22, 2. The stock pass (8,500 nodes / 9 s per seed) and the historical-hint pass (36,000 nodes / 27 s) each examined all 31 states (10 anchor-16 children plus 7 and 14 original triples). Neither pass produced a zero-open root; the smallest historical results at `22/16` and `2/10` were 43 and 32 open leaves, respectively. [Historical.py](Historical.py) is optional and reads only disposable prior search hints; previous statuses have no effect on acceptance.

[ECM discovery](Factor137.sh), [extended ECM](EcmTail.sh), and [ECPP export](Promote137.py) made four stock closures practical. The new complete `36` block factors are `507937`, `256716037820965228521474255317`, `645444977382258628744169991969390030181889`. The complete `42` block factors are `235342910241088535054957`, `2364527447788392236387718081705157709569075385406978312967135180751`; the latter is `3 mod 4` and cannot be Euler. For `48`, the full exact output consists of `8933`, `745603139`, `152451808700493611`, `48577459158448464973` and `74592720028925948294624190608903779259095979579427281`. The last two are prime-chain checked in cold replay when used. `v137=40` has known complete output factorization, but the explicit long-factor split still leaves its exact valuation 1 open; valuation 2 closed in production only and is not credited here. Additional bounded [forced-prime split discovery](Split.py) tested anchor22/2. Separately, the [i10 stock complement](I10Stock.json.gz) cold-closes `v_2346320474383711003267∈{2,4,8,10}` for **each** of the two anchor-16 `v137=10` states (counts respectively `57,1,1,33` and `44,1,1,7`, all with zero open). The only stock residual in each exact i10 split is valuation 6. The corresponding independent checker is `python -I -S -B -X int_max_str_digits=0 Research/P19I00009/A/ReplaySplit.py --packet Research/P19I00009/A/I10Stock.json.gz`; the four-child stock complement alone is not a closure of either i10 state.
