# Exact satellite exponent 4 in the t=18 fiber

Scope: `(19,18)`, `N≤10^2400`, `v_Q(N)=18`, and `v_S(N)=4`, where `Q=σ(19^18)` and `S=682621057`. This packet closes the full satellite-exponent-4 branch, not the full t=18 fiber.

The fixed output `σ(Q^18)` forces `S`. The fixed output `σ(S^4)` forces the prime `A=217129446082437846693443687448458501`; its ECPP witness is packaged in [Forests.json.gz](Forests.json.gz). Since the fixed output has valuation 1 at A, pricing the positive exponent of A against the other compulsory prefix factors already rules out all exponents `e≥44`. For each earlier exponent [Replay.py](Replay.py) independently enumerates Euler parity, exact-base output conflicts, compulsory odd output size and fixed-prefix overabundance. Exactly `e∈{1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21}` survive this stage.

At `e=9`, A is Euler and its output supplies `3,5,11`. Together with the fixed rows, the three compulsory squares already give a lower abundancy strictly above 2. For `e∈{5,6,8,10,12,13,14,16,17,18,20,21}`, the compressed packet contains separate forests proving strict lower size. The replay checks primality and compulsory root valuations, unique ownership and reachability, and strict overabundance for each support ban; any saturated exact base is added separately as an output constraint. Compose's capped-head forest and an exact independent parity-budget recurrence both produce `N>10^2400`. No search hints or factor bank are used in replay.

The three remaining first-axis exponents are refined by one compulsory prime each. Replay computes each exact live second axis again and checks the ECPP witness and the same two forest recurrences at every listed leaf. The exponent `e=4` closes by all three leaves; for `e=2`, daughter exponents `5,17` instead fail minimum abundancy with the compulsory squares of `3,7,11,13`.

| `e=v_A(N)` | Compulsory daughter `p` | Certified packet | Remaining `v_p(N)` |
|---:|---|---|---|
| 1 | `11737995787784508957370725886499` | [Daughters1](Daughters1.json.gz) | `10` |
| 2 | `2274709583594881869161734565776828765441` | [Daughters2](Daughters2.json.gz) | `4` |
| 4 | `19048100074488788091781513290339911265583125197211000197798842068759199496586580914710266913791094584632851` | [Daughters4](Daughters4.json.gz) | none |

Those two cells are refined a third time by primes `3083` and `44478704592031`, respectively. Both are `3 mod 4`, so their compulsory exponents are even. Exact enumeration leaves the even exponents from `2` through `122` and `40`, respectively. The [3083 forest packet](Third1.json.gz) closes the whole `v_A=1` residual. The [44478704592031 forest packet](Third2.json.gz) leaves only exponents `12,16`, which are split by the compulsory primes `292614709` and `17749`, respectively. Their exact fourth-axis covers are [Fourth12](Fourth12.json.gz) and [Fourth16](Fourth16.json.gz); the latter closes all its 60 leaves. The former closes 34 of 35 leaves, leaving only `v(292614709)=22`. That last case compels `1592440477`; its exact axis has 17 surviving exponents, of which 15 close by [Fifth](Fifth.json.gz) forests and two (`5,17`) by strict minimum abundancy. In all, the nested proof has 191 forest leaves and 38 separate strict minimum-abundancy contradictions. The open complement is empty; see [Receipt.jsonl](Receipt.jsonl).

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Low4/Replay.py
```
