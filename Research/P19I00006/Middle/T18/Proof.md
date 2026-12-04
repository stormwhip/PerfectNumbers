# (19,18), t=18: partial exact satellite coverage

**The first fiber `t=v_Q(N)=18` remains OPEN.** Assume `N≤10^2400`, `19^18 || N`, and `Q^18 || N`, with `Q=σ(19^18)` certified prime. There are no canonical bans. Set `S=682621057`, `A=σ(Q^18)=19·S·C`. The first valuation of each scope below is always `t=18`; the secondary valuation is `f=v_S(N)`. No result applies to another first fiber or to an exact key without its stated hypotheses.

## Satellite domain and arithmetic exclusions

[Replay.py](Replay.py) authenticates both primes and recomputes the product. The 405-digit cofactor `C` is composite by Fermat witness 2, is 5 modulo 8 (hence not a square), and is coprime to the fixed bases 19 and `Q` and to `S`. A prime dividing `C` cannot divide `Q−1` because it would divide `19`; it has order 19 for `Q`, and is therefore 1 modulo 38. Testing every positive candidate in that residue class from 39 through `10^7` proves every prime divisor is strictly larger than `10^7`; it does not establish squarefreeness or a complete factorization.

`f≥1` and `19^18 Q^18 S^f C` divides `N`. The strict raw size tail starts at `f=177`. Euler parity removes 44 values `f=3 mod 4`, and the exact odd-sigma LCM size test removes 66 more; the **66** surviving secondary values are exactly `1≤f≤88`, `f≠3 mod 4`.

- `f=29`: the exact sigma rows force 3, 7, 11 and 31. Their ordinary squares, together with the prefix, have strict abundancy above 2.
- `f=66`: [Satellite66.json](Satellite66.json) contains an 86-level ECPP certificate for a 580-digit prime `p≡3 (mod 4)` occurring exactly once in the residual. Its mandatory top-up gives strict size with floor `log10` 2588.
- `f=84`: three distinct primes certified by [Satellite84.json](Satellite84.json) divide the output residual exactly once, and all are 3 modulo 4, so each requires at least one further copy. The resulting strict lower bound has floor `log10` 2427. This is also covered by the forest replay and counts only once.
- `f=88`: the sigma output of the satellite is the disjoint block `W=Φ_89(S)`. It has exact valuation 1 at 179, and `W/179` is 3 modulo 4, so another prime 3 modulo 4 has odd valuation there. Since `89∤W`, every prime factor of `W` is 1 modulo 178, hence at least 179. Both top-ups are mandatory (neither can be Euler), and their product exceeds the available integer budget 634.

## Forest certificates (19 closed secondary scopes)

[ReplayForests.py](ReplayForests.py) binds each leaf of [SatelliteForests.json.gz](SatelliteForests.json.gz) to the complete three-row exact prefix `[(19,18),(Q,18),(S,f)]`. It checks primality, edge disjointness and compulsion against that prefix, then requires both the bounded-head Compose lower bound and a separate exhaustive parity-budget recurrence to be strictly over `10^2400`. For odd `f`, `S` occupies the unique Euler slot; the independent recurrence uses all-even exponents. Relaxing this to an optional second Euler slot would fail to confirm `f=49,73`; it is unnecessary. All-even and open-Euler forest algorithms are loaded from the existing repository validators, with no dependency on the factor bank or scratch discovery data. Forest scope: `41,49,50,53,54,62,64,65,68,69,73,74,76,77,80,81,84,85,86`.

The union of arithmetic and forest certificates has **21** exact secondary scopes. The exact uncovered complement has **45** values:

`1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,30,32,33,34,36,37,38,40,42,44,45,46,48,52,56,57,58,60,61,66,70,72,78,82`.

## An independent restriction on the internal Euler position

If the Euler prime `r` divides `σ(Q^18)` and `v_Q(r+1)≥9`, then it is neither 19 nor `S`, so it divides `C`. With `M=Q^9`, we have `r≥2M−1` and `C/r≡−C mod M`. The least positive residue yields `(2M−1)·(−C mod M)>C`, impossible. Thus the internal-to-`σ(Q^18)` Euler position has `v_Q(r+1)≤8`. This does not assume anything about Euler primes dividing only the satellite output or lying outside both outputs, and it is not a complete secondary-scope exclusion.

## Cold replay and discovery boundary

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Replay.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/ReplayForests.py
```

Both commands completed with exit 0. The deeper scratch ECM attempt on `C` (stage-one bound `10^6`, 360-second cap) expired without a reported factor; this is discovery only. Neither the pricing needed for the remaining low-mass branches nor the existence of any completion is inferred from the OPEN labels.
