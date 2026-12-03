# Exact donor and satellite factorizations close the whole `f2.h8` cell

**The final stage is `PROVED`; intermediate stages below remain `OPEN`.** Set `U=51097710359200447`. The [factor checker](CheckFactors.py) verifies `σ(U²)=3·31·7493058461881·3746802582418798429` and certifies all five listed bases by deterministic 64-bit primality. ECM was discovery only. Each of the two new factors occurs with valuation one in this output; neither is presumed to have exact valuation one in `N`.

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

## Fourth-row factorization: 14 → 5 open occurrences

For `p=3746802582418798429`, ECM found `33956334856021` in `σ(p⁴)/798872521`, leaving `7265156149453162894712237897179539287905206408500801`. The first two factors pass deterministic 64-bit primality; the last has a three-level [offline ECPP chain](DaughterRegistry.json), independently checked by the native verifier. This factorization supplies enough extra information to close nine of the eleven square-row states. The pinned [further tree](Further.tree.gz) contains 38,407 closed and **five open** leaves: two with `v_U=2`, and one each at `v_U=4,6,10`. Within the two unresolved square-row states, only the `p⁶` child remained open in the focused search; other per-state children were not installed into the monotone parent. The guard imports the additive ECPP registry separately, leaving all earlier stages independently replayable without it. Still no complete second-cell credit.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H8/Satellite/CheckFurther.py
```

## Complete donor outputs at heights 4 and 6: 5 → 3 open occurrences

ECM split the residual composite factors in `σ(U⁴)` and `σ(U⁶)`. The [additional donor registry](DonorRegistry.json) has two 20-digit subjects and a 57-digit subject; the [native cold checker](CheckLast.py) verifies both complete factorizations and all ECPP chains before accepting the new [standalone tree](Last.tree.gz). It contains **38,411 closed / 3 open** leaves. The exact open line numbers in native zero-based numbering are **87,651 and 97,926** at `v_U=2` (only the `p⁶` child has resisted focused closure in each), and **102,986** at `v_U=10`. The two unresolved output remainders are 100 digits in `σ(p⁶)/(43²·8821·67103)` and 168 digits in `σ(U¹⁰)`. Unsuccessful factoring is not evidence of primality. This is still **zero complete second cells**, so the original denominator and survivor list are unchanged.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H8/Satellite/CheckLast.py
```

## Complete exact second-cell proof: 3 → 2 → 0

The `v_U=10` state closes through the forced ordinary prime `1667947`. Its native split has 17 bare even children (2 through 34); exact constraints immediately close ten, then certified size or forests close the seven survivors `{2,4,8,10,12,14,16}`. In the height-16 child, the [certified 100-digit owner](U10Owners.json) has only the size-feasible Euler exponent 1, and its exact return raises the checked mass floor to 2477. The two remaining square states both reduce to `p⁶`; [FactorDB](https://factordb.com/api?query=2527948343833728807599050575573825538476924654906412359896785997380392417799264680244481019559801553) supplied three discovery candidates for the 100-digit remainder. The cold check independently verifies the full factor product `43²·8821·67103·32176372101382638403·2390370731328165677987487339815394209·32867438363907934048781668387244880736854139` and all [local ECPP chains](P6Registry.json), then verifies every leaf. No website or producer is needed for acceptance.

The [complete native tree](Complete.tree.gz) has **38,889 checked terminal leaves and zero open**, proving the exact `(19,30):f=2,h=8` second cell. This is one new complete second cell beyond the [frozen 120-cell residual](../../Receipt.jsonl#L23), now leaving `f=2` second values `{1,2,4,6,10,12}`, and 119 total second values across the same four first fibers. No full first fiber, canonical key, or singleton shard closes. The original frozen receipt is unchanged; [Manifest](Manifest.json) pins each standalone stage.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H8/Satellite/CheckComplete.py
```
