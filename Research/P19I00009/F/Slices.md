# F continuation — one complete 137 slice, not an original tuple

At base `52f4c867`, the `(f,h,anchor,pivot,height)=(2,6,16,187304926621,16)` inherited [open-child inventory](../../Dec04Frontier2400/Root1930/Paired/ColdSupplement.json#L147-L176) includes `v137=40`. [Slice40.py](Slice40.py) checks the actual `?` child in the pinned gzip and that the baseline overlay did not replace it. It then excludes **the entire exact child with `v137=40`**, with no stock search, no deeper children and no assumption on the remaining unfactored part. This is one child of an original open tuple, not an entire tuple, second cell, first fiber, key or shard.

## Proof transfer and independent replay

The exact state is `19³⁰,T²,S⁶,43534329360652033¹⁶,187304926621¹⁶,137⁴⁰`. In the `Φ41(137)` output block, two certified forced owners `295201` and `17226397` each appear exactly once and are disjoint from the fixed rows. The size and structure of the remaining 73-digit cofactor are immaterial. The proof applies the PR30/PR32 lesson that rough-block odd demands may be priced through explicit mandatory owners rather than paying both an anonymous parity reserve *and* an owner row. Both owners are `1 mod 4`; a blanket ordinary-only assumption would be invalid. Their prices carry explicit named Euler alternatives; the ordinary case uses exact exponent and fixed capacity checks and replaces, rather than supplements, the anonymous supplier rebate. No separate rough-block premium is added on top of these owner minima.

For receivers ordered `(S,43534329360652033,187304926621,T)`, the exact debts are `(5,15,15,1)`. The [BanCost route](../../Dec04Frontier2400/Root1930/Paired/BanCost.py) gives floors `2763` for the named-Euler/nonlinear cover and `2422` for its complementary linear cover, weakest return vector `(1,6,12,1)` exterior. The separately written [PairedAudit Many route](../../Dec04Frontier2400/PairedAudit/Many.py) gives **2422 without using the local h6 bans**. Both compare the underlying rational bound strictly to `10^2400`, rather than accepting a rounded logarithm. Discovery of the two factors was coordinated with A; this is a different arithmetic proof from A's stock searches on other slices.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/F/Slice40.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/F/Linear6.py
```

## Exponent 10: two complete hybrid slices (anchor 16, pivot heights 16 and 18)

[Slice10.py](Slice10.py) validates the pinned prior open `v137=10` child for each of the two original tuples and rederives the exact domain `v_J∈{2,4,6,8,10}` at certified compulsory `J=2346320474383711003267` from `σ(137^10)`. For `v_J=2,4,8,10` it independently cold-replays the respective four stock trees of [A's stock packet](../A/I10Stock.json.gz), at inherited depth limit 252 using only rederived branch guards. The `v_J=6` child uses the same analytic calculation for both parents: `σ(J^6)=29 L` for the 127-digit certified prime `L` in the [minimal two-subject ECPP registry](D6Registry.json). Exact `XD` with the incoming L factor prepaid eliminates `v_L≥3` before splitting; the exact enlarged output at `v_L=2` then makes `XD>10^2400`. At the only surviving exponent, `v_L=1` fixes the unique Euler row. A three-receiver ordinary price on `(S,A,P)`, verified by both BanCost and the independent no-local-ban Many route, closes this last child. No unexplained stock holes are treated as exclusions.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/F/Slice10.py --pivot-height 16
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/F/Slice10.py --pivot-height 18
```

Each command proves exactly one whole `v137` child and returns its full scope, with no deduction for the parent original tuple or sibling 137-heights. Timed cold replays: x16 **15.88 s**, four stock terminal counts `57/1/1/33`, analytic floors `2881/2879`; x18 **16.72 s**, stock `44/1/1/7`, analytic floors `2948/2946` (BanCost/independent). All stock trees had zero open leaves. `--d6` checks the analytic branch alone and requires no A stock packet.

## Anchor 22 / pivot 47^16: independent recomputation of forced Q heights 4 and 6

[Anchor22Audit.py](Anchor22Audit.py) independently checks the two late `Q=7550870927` heights for the exact `(2,6,22,47,16)` parent. It rebuilds the arithmetic domains **without** the h6 support bans used by A's discovery, validates five large subjects in [Anchor22Registry.json](Anchor22Registry.json), and uses the separately written PairedAudit `Many` routine for every live child. For `vQ=4` the additional forced prime has heights `{2,4,6}` and floors `2478,2707,2996`; for `vQ=6` its additional forced prime has heights `{1,2,4,5,6,8,9,10}` and floors `2773,2486,2631,3146,2859,3116,3338,3165`. Each underlying comparison is strict. The former `2396` obstruction is precisely `vQ=6` and secondary height `2`; the new verified owners raise the independent minimum to `2486`. This checker does **not** count A's stock complements or close the original tuple itself.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/F/Anchor22Audit.py
```

Cold replay exited zero in **78.79 s**. The exact `vQ=4` domain contains one more value without the support bans (`4`, independently priced at 2707), so the check does not assume that restriction.

## Exponent 6: what still obstructs this approach

The authenticated `v137=6` child has forced owners `8933·745603139=Φ7(137)`. The same BanCost ordinary/named Euler model reaches 2694 for the named/nonlinear cover and only 2273 for the generic linear side. [Linear6.py](Linear6.py) computes the exact dangerous return-window census of this relaxation. For each return mass `M`, enumerate internal block possibilities with the positive complementary class, and exterior `q=2Mk−1` with odd `k` and inclusive cap

`min(floor(10^2400/(XD)), floor(M²/L), floor(sqrt(3 M Y C/(2L))))`,

where `Y` is total return mass, `C` the largest covered ordinary owner minimum (or 1), and `L` the current raw lower bound divided by `10^2400`. Equality is retained. The exact run found **zero internal block pairs** but **1,288 exterior return vectors** whose odd-multiplier windows remain nonempty; the largest odd upper endpoint is `2315369474261162540606562625585107622924736603044318626287637287368689737644371642677` on `(2,11,1,1)`. The weakest exterior price has vector `(3,12,0,0)`. These windows are not primality or existence findings. Tightening these windows would require stronger exterior supplier information; the independent coarse-block price already fails here. The F work makes **no exclusion of exponent 6**.
