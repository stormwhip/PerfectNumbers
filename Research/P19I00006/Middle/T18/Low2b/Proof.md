# Exact receiver exponent 16 in satellite 2

Scope: canonical key `(19,18)`, `N≤10^2400`, `t=v_Q(N)=18`, `v_{682621057}(N)=2`, and `v_{40214467387}(N)=16`. The fixed sigma output compels prime `18757699 ≡ 3 (mod 4)`. Its exponent is positive even; the independent arithmetic in [Replay.py](Replay.py) gives exactly the even exponents from 2 through 82 before the forest and overabundance cuts. The integer raw tail starts at 166.

[Forests.json.gz](Forests.json.gz) combines separate forests and minimum-abundancy contradictions. Replay verifies root primality and compulsory valuations, single ownership and reachability, output saturation, and every proposed support ban. Both the Compose and independent strict integer recurrences must exceed `10^2400`. The unresolved receiver exponents are refined by compulsory new primes. The [h=18 packet](Child18.json.gz) uses `1315074464435700951907`; the [h=22 packet](Child22.json.gz) uses `1177885063`. The [h=30 packet](Child30.json.gz) and [h=36 packet](Child36.json.gz) both use `3739`. The complete cover has 169 forest leaves and 3 strict minimum-abundancy contradictions, leaving no exponent in this scope. This does not close the whole satellite exponent 2 or the whole t=18 fiber. See [Receipt.jsonl](Receipt.jsonl) for the exact proved leaves and complement.

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/Low2b/Replay.py
```
