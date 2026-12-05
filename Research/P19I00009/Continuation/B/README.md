# P19_I00009 continuation B — exact f=12 frontier

Scope: `N ≤ 10^2400`, canonical key `(19,30)`, exact `v_T=12` for `T=243270318891483838103593381595151809701`, exact second prime `S=130027`. [Scope.py](Scope.py) reconstructs the inherited roster and checks the frozen [Coverage](../../Coverage.json). The **30 original second cells** are `2,4,6,8,10,12,14,16,18,22,24,26,28,30,32,34,36,38,40,42,44,48,50,52,54,58,60,64,66,70`. Historical closed cells 72 and 78 are not counted anew. This continuation excludes original second cell **`(12,70)`**. The complement is the same roster without 70 (**29 whole second cells**); the f=12 fiber and shard remain open.

## h70 exact continuation

[Close70.py](Close70.py) reconstructs the complete 23-way `P=854308671269` split from the original second-cell seed, checks disjoint prior and new branches, and validates every new cut. Any command omitting `--cold-history` verifies the new cuts only and cannot claim a cold whole-cell exclusion. Its `--cold-history` option also cold-replays the older h70-only certificates. This is **not** the global entry point.

| Exact `v_P` | Forced secondary owner | New exclusions | Residual |
|---:|---:|---|---|
| 10 | `17970716453` | `1,2,4,5,6,8,9,10,12,14,16` (all previously open) | none |
| 12 | `25745632823` | `2,4,6,8,10` (all previously open) | none |
| 4 | `2381199103376877204150795161` | `1,2,4,5,6,8,9,10,12` (entire exact split) | none |
| 2 | `40043070799` | every even height from `2` to `32` (entire exact split) | none |

For the last h70 prefix `[12,70,854308671269,2,40043070799,2]`, the [carrier checker](Carrier.py) first prices `(T,S,P)`. This excludes named and anonymous nonlinear Euler, every unnamed interior linear Euler, the named exterior emitter, and both compulsory anonymous exterior emitter roles. Carrier indices 13 and 71 exhaust 3,480 and 3,086 lifted CRT steps, respectively, with no surviving divisor window. The genuinely free ordinary emitter still has 406 conservative slices over 48 Euler-return coordinates. The four-target price on `(T,S,P,Q)` (gaps `(11,69,1,1)`) covers the same whole exact prefix and excludes every genuinely free emitter slice after 237 short-window tests. These two projections are combined by role rather than by adding their leaf or coordinate counts. The [compact cold receipt](Close70Replay.jsonl#L1-L3) records the two final projections and the full binder's empty primary complement (`closed=true, history_replayed=true`).

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Scope.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Close70.py --cold-history --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Carrier.py 2 --target both --project
```

[Roles.py](Roles.py) transfers the h72/h78 normalized receiver price and certified forced-owner rows. It uses strict integer/rational bounds and caps the exponent of every known owner under exact root demand and receiver capacity. For interior linear Euler use compatible CRT classes for the base and its positive complementary divisor, tighten reciprocally, then use modular-square floor sums or short exact division. For exterior linear Euler, the named emitter pays its actual ordinary row in place of its minimum; a free emitter and a compulsory carrier emitter each get a separate disjoint mass cap. The carrier version lowers `q` by exact return and divisibility filters, uses lifted root classes for each active target, charges input top-up when the emitter's power exceeds what its compulsory block can prepay, and verifies divisibility by direct/reciprocal intervals or a modular-square empty-window count. Every uncompleted window remains open. Each nonsquare carrier independently needs an odd-valuation top-up because the peeled blocks have verified exact product and pairwise coprimality, and the Euler prime is assumed exterior. In the carrier path, the admissible progression `1 mod 2d` is used only after verifying the block is nonramified (`gcd(Z,d)=1`).

## h38 analytic graft

[Cut38.py](Cut38.py) binds the inherited 22 open states against a cold replay of the h38-only V22 history, then excludes original open row **45366** at depth 7. Exact seed SHA-256: `c138dfdc24664d6457bf8620537ab58197582ed9b13542a2248d49e3665e97cf`. Targets `(T,S,17970716453)` have gaps `(11,37,17)`; the worst named/nonlinear floor is 2731, and all 5,108 price coordinates are excluded for unnamed interior linear Euler or exterior Euler. The h38 second cell remains open over 21 exact prefixes. `--fast` rechecks the same frozen seed without rebuilding historical ancestry. The [cold two-line receipt](Cut38Replay.jsonl) records the eligible row, strict price and ordered complement.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Cut38.py
```

## h52 and h60 exact primary-owner cuts

[Mid.py](Mid.py) rederives each original cell and the complete affordable split on `P=854308671269`. The offline discovery factors `153717609251 | Φ53(S)` and `66491·192029·14687947 | Φ61(S)` are authenticated by deterministic primality and exact divisibility in replay; their large cofactors remain anonymous. The mass-only h58 pass with `84017 | Φ59(S)` produced no cut; its separate owner-price continuation is below. The h52 and h60 reserve cuts have integer lower-bound floors 2429 and 2403, respectively. The three-target screen handles ten h60 heights; the cheaper pair `(T,S)` with full role bounds handles `26,28,30,32`, whose interior, named, free and compulsory-carrier alternatives are all empty.

| Cell | New exact excluded `v_P` | Remaining |
|---|---|---|
| `(12,52)` | `38` | Original 29-height split minus `38` (28 heights) |
| `(12,60)` | `13,14,17,20,21,22,24,25,26,28,29,30,32,33,34` | `1,2,4,5,6,8,9,10,12,16,18` |

Neither whole cell is excluded. The independent batch exited 0 and reports both exact complements.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Mid.py --accepted
```

### Second h60 batch

[MidNext.py](MidNext.py) independently replays the four new h60 cuts and checks that they are disjoint from the first batch's 15 heights. The fixed-Euler cuts `5,9` have lower-bound floors 2542/2656. The all-role cuts `16,18` have worst named/nonlinear floors 2846/2918; all 5,612/4,693 linear return coordinates have no feasible interior or exterior role. The precise combined complement is now **`{1,2,4,6,8,10,12}`** under the same mandatory owner `P`. Height 1 did not close in the budgeted test (paired fixed-Euler floor 2343).

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/MidNext.py --check
```

This checker assumes the separately replayed history `Mid.py --accepted`; it does not repeat it or claim the whole h60 cell.

### First h58 batch

[Cut58.py](Cut58.py) independently reconstructs the 27-height split on `P`, excluding **`17,21,25,26,28,29,30,32,33,34`**. The five odd heights have fixed Euler, with ordinary-price floors at least 2920. The five even heights use the cheaper `(T,S)` bank, with named/nonlinear floors at least 2580 and no feasible interior or exterior linear Euler. At height 28, all 24 reciprocal windows are cut by the modulus-squared count; the other even heights need no such cut. The exact remaining heights are `1,2,4,5,6,8,9,10,12,13,14,16,18,20,22,24,36`. The h58 cell is still open, and the old h52/h60 commands have not changed.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Cut58.py --check
```

### Second h58 batch

[Cut58Next.py](Cut58Next.py) adds disjoint exclusions **`22,24,36`**. For 22 and 24 the three-target named/nonlinear floors are 3009 and 3095; all 3,532 and 2,116 linear coordinates have empty interior and exterior projections. For 36, `17970716453` is compulsory and at most its first power is affordable under the old demand. Adding its exact height-one output then gives size floor 2404, strictly above `10^2400`, so its complete compatible height split is empty. No newly discovered sigma factor is needed. The exact remaining primary heights are **`{1,2,4,5,6,8,9,10,12,13,14,16,18,20}`**.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Cut58Next.py --check
```

## Verification boundary

The owner facts in [Low70.py](Low70.py) are reused as candidate labels only. Every counted label is shown to divide the exact unmet output and is authenticated by deterministic 64-bit checks, a historical offline ECPP chain, or a rechecked Pocklington witness. Neither external factorization services nor new factoring are needed for cold replay.
