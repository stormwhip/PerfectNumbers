# Partial first fiber t=16

Scope: canonical `(19,18)`, `N ≤ 10^2400`, `Q=σ(19^18)`, `v_Q(N)=16`. The proved prime `R=5521838991802805552462341` divides `σ(Q^16)` exactly once. The [conditional forest](ExactR2.json.gz) excludes the entire branch `v_R(N)=2` and no other branch. Eight root primes, 1149 owner edges and the two abundance-derived bans `5,11` are verified. Two integer forest recurrences each exceed the bound; the Compose lower bound has 8057 bits.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Large/T16/Replay.py
```

An exact finite scan checks parity, oversupply in the fixed prefix, and the compelled divisor `X·S/gcd(X,S)` for `X=19^18Q^16R^e`, `S=σ(X)/(1+[e odd])`, then stops at the strict monotone naked-power tail. After excluding `e=2`, it leaves precisely `[1,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33]` relative to these tests. The whole first fiber remains **OPEN**. Exploratory whole-prefix forest growth has reached 1433 owned edges but a lower bound only about `10^2035.43`. The weakest reconstructed exponent combinations include exact `v_R=16` and Euler `v_R=1`; large unresolved sigma portions remain. The exploratory bounds are not proof claims.
