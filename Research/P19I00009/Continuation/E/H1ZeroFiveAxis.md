# A literal 5 axis in the zero-three h1 market

When `p` is an unfixed ordinary prime and `u` is even, the odd index `u+1` cannot contain the factor 2. For `v5(σ(p^u))=c>0`, necessarily `p≡1 (mod 5)`: the possible nontrivial orders modulo 5 are even. Then LTE gives `c=v5(u+1)`, so `u≥5^c−1≥2c`. Combine this fixed class with the T/19 classes from the [previous proof](H1ZeroMarket.md). For each `c>0` append `×5` to the CRT modulus, and append `×5^(4c)` to the denominator of the squared normalized price. Because `u≥2c`, the larger price threshold still admits only the least CRT representative. Applying the same least-index relaxation as before proves that the [five-axis census](H1ZeroFiveAxis.py) covers every negative-price base; the finite work cap leaves any interrupted census unresolved. No odd input powers are allowed because Euler is already fixed at `42409^1`.

The [exact scoped DP](H1ZeroFiveAxisReplay.py) combines all four fixed receiver capacities, and gives the three priced axes their exact full deficits. A single ordinary input is paid once. Named columns are compulsory, while an unlisted base may be omitted or chosen once. Anonymous carrier and rough parity debt only limit affordability, and never appear a second time in the normalized size price. The complete outer census uses 3,757 candidate representatives and keeps eight bases conservatively, prior to child-local guards.

For the ten marginal leaves `400,396,380,382,372,364,366,358,354,352`, exact floors now range from 2871 to 2953. All are strictly excluded, yielding **182→172** in the separate `v5` cover; downstream bookkeeping and older covers are not modified.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1ZeroFiveAxisReplay.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1ZeroFiveAxisReplay.py --manifest
```
