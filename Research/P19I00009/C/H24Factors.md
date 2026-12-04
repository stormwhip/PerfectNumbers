# f18.h24: full exact secondary sigma factorization

The only discovery input was the 84-digit composite remainder `477251469619852026329474004785202803215195446842905519099292734692865010019895451388001`. An at-most-100-second local GMP-ECM run, limited to 24 curves at `B1=100000`, split this into four prime factors. The [stock exact replay](H24Factors.py) verifies the remainder and full `σ(42409^24)` independently, by multiplying all factors and proving each using deterministic 64-bit tests or the [offline ECPP chain](H24OwnerRegistry.json). Replay does not require ECM or PARI.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H24Factors.py
```

[Emitter-specific pricing](H24Price.py) then gives exact named/nonlinear and named exterior emitter floors of **2569** and **2529**, respectively; those branches are impossible. The unnamed interior and unnamed exterior branches remain, with floors **2241** and **2202**. The factorization does not close the original cell. The [receipt](H24PriceReceipt.json) is checked with:

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H24Price.py --check
```

[The bounded no-scan projection](H24Windows.py) uses the only remaining anonymous output block, the peeled `Φ19(T)`. Interior divisors and their cofactors must be `1 mod 38`, combined with the exact Euler return class and `q=1 mod4`. Exterior emitters either touch that block or pay it in full as disjoint input. The projection uses the already verified impossibility of named exterior emitters. Its [exact receipt](H24WindowsReceipt.json) has **100 interior** and **248 exterior** coordinate pairs; 34 exterior pairs still permit a completely disjoint anonymous emitter. Some windows are short, but the largest interior and exterior trial counts have 105 and 132 decimal digits, respectively. It does not scan candidate primes or close either position.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H24Windows.py --check
```
