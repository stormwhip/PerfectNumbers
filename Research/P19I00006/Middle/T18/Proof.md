# (19,18), t=18: complete exact satellite coverage

**The first fiber `t=v_Q(N)=18` is excluded under the size bound.** Assume `N≤10^2400`, `19^18 || N`, and `Q^18 || N`, with `Q=σ(19^18)` certified prime. There are no canonical bans. Set `S=682621057`, `A=σ(Q^18)=19·S·C`. The first valuation of each scope below is always `t=18`; the secondary valuation is `f=v_S(N)`. No result applies to another first fiber or to an exact key without its stated hypotheses.

## Satellite domain and arithmetic exclusions

[Replay.py](Replay.py) authenticates both primes and recomputes the product. The 405-digit cofactor `C` is composite by Fermat witness 2, is 5 modulo 8 (hence not a square), and is coprime to the fixed bases 19 and `Q` and to `S`. A prime dividing `C` cannot divide `Q−1` because it would divide `19`; it has order 19 for `Q`, and is therefore 1 modulo 38. Testing every positive candidate in that residue class from 39 through `10^7` proves every prime divisor is strictly larger than `10^7`; it does not establish squarefreeness or a complete factorization.

`f≥1` and `19^18 Q^18 S^f C` divides `N`. The strict raw size tail starts at `f=177`. Euler parity removes 44 values `f=3 mod 4`, and the exact odd-sigma LCM size test removes 66 more; the **66** surviving secondary values are exactly `1≤f≤88`, `f≠3 mod 4`.

- `f=29`: the exact sigma rows force 3, 7, 11 and 31. Their ordinary squares, together with the prefix, have strict abundancy above 2.
- `f=66`: [Satellite66.json](Satellite66.json) contains an 86-level ECPP certificate for a 580-digit prime `p≡3 (mod 4)` occurring exactly once in the residual. Its mandatory top-up gives strict size with floor `log10` 2588.
- `f=84`: three distinct primes certified by [Satellite84.json](Satellite84.json) divide the output residual exactly once, and all are 3 modulo 4, so each requires at least one further copy. The resulting strict lower bound has floor `log10` 2427. This is also covered by the forest replay and counts only once.
- `f=88`: the sigma output of the satellite is the disjoint block `W=Φ_89(S)`. It has exact valuation 1 at 179, and `W/179` is 3 modulo 4, so another prime 3 modulo 4 has odd valuation there. Since `89∤W`, every prime factor of `W` is 1 modulo 178, hence at least 179. Both top-ups are mandatory (neither can be Euler), and their product exceeds the available integer budget 634.

## Forest certificates (54 closed secondary scopes)

[ReplayForests.py](ReplayForests.py) binds each leaf of [SatelliteForests.json.gz](SatelliteForests.json.gz) to the complete three-row exact prefix `[(19,18),(Q,18),(S,f)]`. It checks primality, edge disjointness and compulsion against that prefix, then requires both the bounded-head Compose lower bound and a separate exhaustive parity-budget recurrence to be strictly over `10^2400`. For odd `f`, `S` occupies the unique Euler slot; the independent recurrence uses all-even exponents. Relaxing this to an optional second Euler slot would fail to confirm `f=49,73`; it is unnecessary. All-even and open-Euler forest algorithms are loaded from the existing repository validators, with no dependency on the factor bank or scratch discovery data. Forest scope: `5,6,8,9,12,13,14,16,17,18,20,21,25,26,28,32,33,34,36,37,38,40,41,44,45,46,48,49,50,52,53,54,56,57,60,61,62,64,65,68,69,70,72,73,74,76,77,78,80,81,82,84,85,86`. The verifier permits an induced ban only when the exact prefix and already forced roots yield a rational abundancy lower bound that becomes strictly above 2 upon adjoining that prime. These scoped bans are not canonical bans.

## Tertiary axis replay

[TertiaryReplay.py](TertiaryReplay.py) proves the prime pivot, its compulsion, the strict size tail and the exact arithmetic-live axis independently of the forest payload. For every packed `e=v_r(N)` it checks the four-row prefix and both forest recurrences, including the Euler-slot restriction.

| Secondary `f` | Forced pivot `r` | Arithmetic-live count | Covered count | Remaining `e` |
|---:|---:|---:|---:|---|
| 10 | 955144268840958380555523412852166018719676227099087415065969996808437926007869738945709 | 6 | 6 | none |
| 24 | 217129446082437846693443687448458501 | 12 | 12 | none |
| 42 | 937381704425261181562002546529 | 11 | 11 | none |
| 58 | 3251862577704370802925211 | 5 | 5 | none |

[NestedReplay.py](NestedReplay.py) covers the exceptional tertiary exponents `(f,e)=(10,1)` and `(42,6)` using one further forced prime each. These nested axes have respectively 7 and 17 arithmetic-live exact exponents; every one of the 24 leaves closes, one by strict abundancy and 23 by strict size floors.

The union has **61** exact secondary scopes (54 forest + 4 arithmetic − the overlap at 84 + four complete tertiary covers). Its exact uncovered complement has **5** values, before any separate packets developed for those scopes:

`1,2,4,22,30`.

All five are closed by supplementary packets: [1 and 2](Low/Proof.md), [4](Low4/Proof.md), and [22 and 30](High/Proof.md). The [join](Join.py) reruns these scopes separately and takes their exact union with the original 61, without double-counting any leaf. Its result has 66 closed satellite exponents and an empty complement.

## An independent restriction on the internal Euler position

If the Euler prime `r` divides `σ(Q^18)` and `v_Q(r+1)≥9`, then it is neither 19 nor `S`, so it divides `C`. With `M=Q^9`, we have `r≥2M−1` and `C/r≡−C mod M`. The least positive residue yields `(2M−1)·(−C mod M)>C`, impossible. Thus the internal-to-`σ(Q^18)` Euler position has `v_Q(r+1)≤8`. This does not assume anything about Euler primes dividing only the satellite output or lying outside both outputs, and it is not a complete secondary-scope exclusion. [Windows.py](Windows.py) treats those positions separately for the remaining even `f`: it proves `D=C·Y` with `gcd(C,Y)=1` for the exact residual, hence internal Euler overlap lies entirely in one block. The corresponding least-residue check excludes every positive `Q`-return from `Y` for `f=2,4`, and returns at least 2 from `Y` for `f=6,8,10`. For an exterior Euler prime, a supplying ordinary row outside the prefix must contribute its prime; low `D`-overlap incurs a strict additional size cost. In particular for `f=58`, capped return `16,17` requires a repeated-prime factor of `D` on that supplier. Windows are necessary only; no squarefree claim is made.

## Cold replay and discovery boundary

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Replay.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Join.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Windows.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/TertiaryReplay.py
```

The second command emits the exact union and complement; the fourth emits the complete and partial tertiary coverage separately. The local factor bank and FactorDB GET were used only as discovery hints for satellite output divisors; the final recurrence checks divisibility and bundled MR64/Pocklington/ECPP arithmetic without consulting those services. In particular `f=52` uses a locally certified 460-digit root and a strict forest floor of 2401. The deeper scratch ECM attempt on `C` (stage-one bound `10^6`, 360-second cap) expired without a reported factor; this is discovery only. The proof does not require splitting `C`: the final nested certificates retain its anonymous mass and price additional named outputs separately.
