# t=1: receiver exponents can be capped before any support split

The receiver price applies to **all** t=1 completions, not just `3|N,5∤N`. Together with the four support branches below it gives a whole-fiber exclusion. Fix `19^18 || N`, `Q || N`, `N≤10^2400`. Q is the Euler prime, and `σ(Q)/2=3262949·16842464147039939` with both factors certified prime. All other exponents are positive even when present.

Let `p` be one of the two mandatory receivers and `r` the other. Exactly one unit of p comes from the exact prefix. No ordinary output from r can contain p: for each eligible odd order dividing `p−1` the tested modular power is nonunit, and the order-one case has sigma congruent to its affordable index, strictly between 0 and p. Thus `r²` can be charged separately from any p-supplier.

For an ordinary supplier `b^e`, where `b` is not already fixed, its odd index is less than p. If the order `o>1` of b modulo p divides `e+1`, then `v_p(σ(b^e))=v_p(b^o−1)` by LTE; order one supplies zero, as does b=p. All eligible odd orders have `o−1≥w`, with `w=12` for `p=3262949` and `w=10` for `p=16842464147039939`. An exception to `b^e≥p^(w v)` at capped valuation v must satisfy `b^(o−1)<p^(w v)`. Such a b equals its least positive representative at depth `min(v,ceil(w·cap/(o−1)))`. The eligible roots modulo p come from its certified cyclic group and lift uniquely; the checker includes every odd residue not proved composite. For each possible exceptional base the rebate is the largest exact ratio `p^(w v)/b^(o−1)` above one; distinct bases are used at most once. Multiply rebates to bound the maximum total shortfall. No assumption that a surviving exception is itself prime is needed.

By checking the raw compulsory mass and valuation demand with capped indices, [ReceiverPrice.py](ReceiverPrice.py) proves the first strict tails are no later than 30 and 16, respectively. A larger actual receiver exponent still forces at least the computed capped number of units; the same prices therefore apply monotonically without enumerating new exceptional bases. In particular, the exact allowed exponent domains are contained in `2,4,…,28` and `2,4,…,14` respectively. The ordinary cap statements do not apply if t is not 1.

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/T1Only3/ReceiverPrice.py
```

## Complete support coverage

The [cold checker](Replay.py) uses the already-checked [both-present forest](../Small/P19f1-P35.forest.json.gz) for `(3∣N,5∣N)`. For each of the other three support patterns (`only3`, `only5`, `neither`), it then checks all seven even exponents of `16842464147039939` below the verified strict tail. The proof includes both the truncated Compose recurrence with a separately accounted tail and a second all-even exhaustive recurrence. Every banned prime beyond the support hypothesis is justified by a strict exact rational abundance test. The final truth table is explicitly checked: no other support pattern remains.

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/T1Only3/Replay.py
```

The command passed the cold replay with all 21 exact leaves and the both-present forest. The optional [forest search](Explore.sh) is discovery only.
