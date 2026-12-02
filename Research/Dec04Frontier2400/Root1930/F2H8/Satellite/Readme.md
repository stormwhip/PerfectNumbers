# Complete donor-square factorization and 87 local closures

**Still `OPEN`, zero change to frozen second cells.** Set `U=51097710359200447`. The [factor checker](CheckFactors.py) verifies `σ(U²)=3·31·7493058461881·3746802582418798429` and certifies all five listed bases by deterministic 64-bit primality. ECM was discovery only. Each of the two new factors occurs with valuation one in this output; neither is presumed to have exact valuation one in `N`.

The [exact arithmetic census](Split.py) for the two satellites uses the common six fixed rows and bans `5,7`; they are a relaxation of each actual leaf, so a leaf's later restrictions can only shrink the census. Prepaid multiplicity is one in each column. With `A=413072548678119968037270164539724036203`, the candidate heights are:

| Fixed height on `A` | Satellite `7493058461881` | Satellite `3746802582418798429` |
|---:|---|---|
| 4 | 2, 6, 8, 10, 12, 16, 18 (raw tail 39) | 4, 6, 10, 12 (raw tail 27) |
| 6 | 2, 6, 8, 10, 12 (raw tail 27) | 4, 6 (raw tail 19) |

The old [partial tree](../Partial.tree.gz) had 108 open states; 103 fixed `v_U=2`. Discovery tried all 103, adding the new factors as candidate hints but not as seed assumptions, and retaining only fully closed branches. The [independently cold-replayed refined tree](Refined.tree.gz) has **35,674 closed and 21 open leaves**. Both old depth-250 occurrences now close by terminal `price` witnesses. The 21 unresolved consist of 16 with `v_U=2`, four with `v_U=4,6,8,10` respectively, and one with `v_U` still undecided. The [checker](CheckRefined.py) pins all exact open occurrence line numbers and independently checks the full native tree from the original seed against the historical offline prime registry. Neither arithmetic census nor proof replay requires ECM, search hints, or any intermediate tree. This does not alter [frozen first or second accounting](../../Receipt.jsonl#L23).

```sh
python -I -S -B Research/Dec04Frontier2400/Root1930/F2H8/Satellite/Split.py
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H8/Satellite/CheckRefined.py
```

## Focused satellite split: 21 → 14 open occurrences

The 16 compound `v_U=2` states have 12–18 native bare-split children each. Checking complete output, prescribed valuations, forbidden primes, and size reduces them to 12 rows with heights `{4,6}`, three `{4,6,10}`, and one `{4,6,10,12}`. A bounded search closes all children in five of these states, plus the independent `v_U=8` leaf and the `v_U`-undecided leaf (all eleven of its native children). The standalone [focused tree](Focused.tree.gz) cold-verifies at **37,874 closed and 14 open**: 11 open `v_U=2` leaves and one each at `v_U=4,6,10`. In the 11 square states, the focused search still needed exactly eleven `3746802582418798429^4` and two `3746802582418798429^6` child proofs; the whole unresolved states are deliberately retained rather than installing incomplete replacements. This stage predates any subsequent factorization of those fourth or sixth row outputs.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H8/Satellite/CheckFocused.py
```
