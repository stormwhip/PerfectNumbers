# Optional widened exact progression sieve

The [source-built helper](GridSieveWide.cpp) accepts `m kmax [prime_cutoff]` where `1≤kmax≤16,000,000` and the cutoff defaults to `1,000,000`. It emits increasing odd `k` and a final `COMPLETE kmax`, compatible with the [order replay](OrderProof.py). This is not a primality proof; the helper only removes proven composites (or banned multipliers). Rejecting small `2m` prevents sieving a prime candidate equal to the screening prime. The odd-index progression uses an exact extended Euclidean inverse and checks its multiplicative identity with 64-bit arithmetic. The Python path remains the independent, smaller-prime baseline.

```sh
c++ -std=c++20 -O2 -Wall -Wextra -Werror Research/Dec04Frontier2400/LinearWide/GridSieveWide.cpp -lgmp -o GridSieveWide
python -I -S -B Research/Dec04Frontier2400/LinearWide/TestGridSieveWide.py ./GridSieveWide
```

The [control](TestGridSieveWide.py) independently applies Python byte-array progression marking and integer modular powers, including odd and even inclusive endpoints and refusal cases. On coordinate `(265,39)` with `kmax=430990`, the older `<1000` sieve and widened compiler both emit exactly the same 259 Fermat survivors. The pre-Fermat populations at `<1000`, `≤100000`, and `≤1000000` are 24,811, 14,989 and 12,439; measured single-run times were 35.20 s, 20.96 s and 17.36 s, respectively. Larger screens can remove extra Fermat pseudoprimes, so equality of the raw survivor list is a control on this coordinate, not a general premise or a requirement to apply the prime-only order test. No coordinate is closed by this benchmark alone.
