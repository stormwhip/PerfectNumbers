# t=18, low satellite exponents 1 and 2

Fix `(19,18)`, `v_Q(N)=18` and `N≤10^2400`. The compulsory prime `S=682621057` is an exact branch axis for this fiber. The [parent checker](../Replay.py) verifies the initial domain and its mandatory factors. These packets concern only `f=v_S(N)` equal to 1 or 2; a proved leaf does not itself close either branch.

- For `f=1`, `S` fills the Euler slot, and `σ(S)/2=7²·67·103963`. The `v_7(N)=2` leaf uses the saturation of 7 (from `σ(S)/2`) and S (from `σ(Q^18)`), so no additional sigma output may contain either prime. The other exact 7 leaves may use saturation only where checked by the product of the fixed odd outputs. Before full forest exclusions, the exact arithmetic domain is the even exponents `2,…,912`; the raw size tail begins at 1826.
- For `f=2`, the ordinary prime `40214467387` is forced by `σ(S²)`. The raw size tail begins at exponent 146; the exact LCM, valuation and abundance inequalities leave the even exponents `2,…,72`.

[ReplayLow.py](ReplayLow.py) reconstructs both scopes and their full domains. It verifies each packet's prime witnesses and forest ownership, all strict rational bans, the exact fixed sigma and optional saturation, and two independent strict integer forest prices. Its terminal record reports the exact set difference, not a provisional factoring bound.

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Low/ReplayLow.py 1
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Low/ReplayLow.py 2
```

## Whole-satellite accounting

- For `f=1`, the even `v_7(N)` cases separate at 2: the exact 2 packet suffices there, and all remaining cases have `v_7(N)≥4`. In that half the compulsory ordinary prime `103963` has 77 live exact exponents `2,4,…,154` after the arithmetic domain calculation (raw even tail 310). Its square case uses the `v_3(N)` split and exact rational abundance exclusions; the other cases use the local forests and the [Low1b](../Low1b/Proof.md) packet. [JoinLow1.py](JoinLow1.py) took the union and cold-replayed all 77; the [receipt](F1Receipt.jsonl) has an empty complement.
- For `f=2`, all exact exponents of `U=40214467387` other than 28 are covered directly or by nested splits: 4 has 17 live exponents of `1832464176502791674251`; 6 has 5 of `σ(U^6)/127`; 10 has 6 of its certified factor of `σ(U^10)`; and [16](../Low2b/Proof.md) has 41 exact pivot exponents including nested columns. At exponent 28 the compulsory ordinary prime 3739 has 65 live even exponents `2,4,…,130`. [JoinLow2.py](JoinLow2.py) cold-replays the direct and nested packets. The [whole `f=2` receipt](F2Receipt.jsonl) confirms all 36 exact receiver exponents and an empty complement.

No scratch contents or online factor status are verification inputs. Factoring supplies candidate output edges; offline replay supplies primality, exact divisibility, scope constraints and both strict prices.
