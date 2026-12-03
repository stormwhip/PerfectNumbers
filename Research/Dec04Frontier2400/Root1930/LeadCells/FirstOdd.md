# Entire first fiber: the compulsory 327689 cannot have even height

Under the key `19^30 ‖ N`, let the previously certified prime `T=σ(19^30)`. Suppose `T ‖ N`. Then `T` is the unique Euler prime, and **all other components have even exponent**. For `r=327689`, direct division gives `v_r(σ(19^30)σ(T))=v_r(T(T+1))=1`. Both `r` and `40961` are prime and `r−1=8·40961`.

Take any other component `s^a`. As `s^a≤10^2400/(19^30 T)`, `a+1≤7719`. If `s≡0 (mod r)` then its sigma is 1 modulo `r`. If `s≡1` its sigma is `a+1`, nonzero modulo `r`. In every other residue class, divisibility of its sigma would imply that a nontrivial order divides both `r−1` and the odd number `a+1`. Such an order is at least 40961, impossible. This includes the case of the compulsory prime's own component. Thus `v_r(σ(N))=1`; odd perfection gives `v_r(N)=1`, contradicting the uniqueness of `T`. No hypothesis on the second pivot or its height has been used.

[Cold verifier](F1Obstruction.py). This closes `f=1` outright and removes the **25 then-live second cells** without counting any previously closed second cell twice. Of the canonical 23 originally live first heights, 19 were already closed and this is the twentieth. Remaining firsts are `2,12,18`, not a whole `(19,30)` key closure. The [two h6 anchor exclusions](NoOrder.py) use the same logic with a different compulsory prime.
