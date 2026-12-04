# Complete first fiber t=16

Scope: canonical `(19,18)`, `N ≤ 10^2400`, `Q=σ(19^18)`, `v_Q(N)=16`. The proved prime `R=5521838991802805552462341` divides `σ(Q^16)` exactly once. Exhaustively splitting the exact exponent `e=v_R(N)` leaves 25 arithmetic-live values, all completely excluded by checked forests and two exhaustive secondary splits. For example, the [e=2 conditional forest](ExactR2.json.gz) has eight root primes, 1149 owner edges and two abundance-derived bans (`5,11`), with strict lower bounds from two integer recurrences. The entrypoint enumerates all corresponding certificate files; passing `--only 2` checks this one exact leaf in isolation.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Large/T16/Replay.py
```

An exact finite scan checks parity, oversupply in the fixed prefix, and the compelled divisor `X·S/gcd(X,S)` for `X=19^18Q^16R^e`, `S=σ(X)/(1+[e odd])`, then stops at the strict monotone naked-power tail. The independently checked forest exclusions are `e=[2,4,5,6,8,9,10,12,13,14,17,18,20,21,22,24,25,26,28,29,30,32,33]`; the secondary splits exclude `e=1,16`, so the residual is empty. The `e=16` branch contains a 395-digit cofactor of `σ(R^16)`, but neither its factorization nor its squarefreeness is assumed. No heuristic factor or exploratory lower bound is an acceptance premise.

For `e=1`, `R` is the unique Euler prime and `(R+1)/2=79U` with `U=34948348049384845268749` proved prime. The secondary scan leaves the 18 ordinary valuations `v_U(N)=2,4,…,36`; it checks every compatible exponent through the first naked-size failure at 88. All 18 exact children are closed, including the weakest [v_U=10 leaf](ExactR1U10.json.gz), with 3624 edges and a 7974-bit Compose lower bound. These children may be replayed via `--only 1 --satellite 10`, replacing 10 with any of the 18 valuations.

For `e=16`, `P=16476979` divides `σ(Q^16)` exactly once, is prime, and cannot be Euler (`P≡3 mod 4`). The same finite exact arithmetic leaves precisely `v_P(N)=2,4,…,60`. All 30 exact children are excluded, including the weakest [v_P=60 leaf](ExactR16P60.json.gz), with three edges and a 7975-bit Compose lower bound. These children may be replayed via `--only 16 --satellite 60`. Both secondary scans stop at their first monotone naked-size failure and retain equality in all lower bounds. All 71 forest leaves passed isolated cold checks; [the receipt](Receipt.jsonl) records the accepted scopes and certificate hashes.
