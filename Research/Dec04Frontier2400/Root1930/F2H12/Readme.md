# Exact `(19,30): f=2, h=12` partial refinement

**PROVED for this exact second cell only.** The [manifest](Manifest.json) pins every stage; the [final replay](CheckComplete.py) checks 3,439 terminal leaves and no open leaves from the original exact seed. The original exactly fixed rows are `19^30`, `T²`, and `Q^12`, where `T=σ(19^30)` and `Q` is the certified second pivot under `f=2`. [FactorDB discovery](https://factordb.com/index.php?id=1100000000441433419) suggested three satellite divisors of `σ(Q^12)`. The cold checker verifies exact valuation one for `1897949`, `4514587723309`, and `6169122262538799894877`: the first two via deterministic 64-bit primality and the last via an [offline ECPP chain](SatelliteRegistry.json). They are not assigned exact valuation one in `N`.

Split on `6169122262538799894877`: there are **17** native size-feasible valuations before charging its output. Nine close by exact size directly; V22 closes `5,8,9,10`. The [cold replay](Check.py) checks the native [partial tree](Partial.tree.gz), pins the four survivor leaves at exponents **`1,2,4,6`**, and reports **604 closed / 4 open**. All searches were bounded per exact child; no incomplete search proof was installed. There is no change to first or second accounting for this work.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H12/Check.py
```

## Independently preserved refinements

- The [narrow tree](Narrow.tree.gz) uses complete certified outputs at the primary satellite's heights 2 and 6 and the additive [owner registry](OwnerRegistry.json). [Replay](CheckNarrow.py): 1,155 closed, open `{1,4}`.
- At the primary height 1, split the other forced base `4514587723309`: exact arithmetic left nine even heights `{2,4,6,8,10,12,14,16,18}` before focused search. The [paired tree](Pair.tree.gz) [replays](CheckPair.py) 2,970 closed, with exact paired residual `{(1,2),(1,4),(4,unsplit)}`.
- The [next standalone tree](Latest.tree.gz) uses the complete secondary fourth output `11·241·64664194841·2423253132967578456940491800843208191`. [FactorDB](https://factordb.com/api?query=156697712739279173875554090552088182554351142631) was discovery only; a [locally verified ECPP chain](FollowRegistry.json) certifies the large factor. [Replay](CheckLatest.py): 3,037 closed, remaining `{(1,2),(4,unsplit)}`.
- Exact completed output factorizations at the deep ordinary donors `43626737954987059²`, `1897949⁶`, and `74935097⁴` close the last branch under primary height 1. The [standalone tree](OnlyFour.tree.gz) plus [new offline chains](LinearRegistry.json) [replays](CheckOnlyFour.py) **3,195 closed, only primary height 4 open**. The 75-digit composite quotient in that row was not treated as a prime. This intermediate stage by itself does not exclude the entire second cell.
- In the last primary height-4 state, split `4514587723309`, whose ten inexpensive children include nine immediately completed searches and one exact residual at secondary height 6. That residual has forced `320041`, with four live exact heights `{2,8,10,12}`; all four are closed by checked witnesses. [The final standalone tree](Complete.tree.gz) uses the [offline chain](FourRegistry.json) proving `σ(320041^10)` is prime. The unknown 75-digit quotient did not need to be factored.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H12/CheckComplete.py
```
