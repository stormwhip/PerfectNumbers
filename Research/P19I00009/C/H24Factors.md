# f18.h24: full exact secondary sigma factorization

The only discovery input was the 84-digit composite remainder `477251469619852026329474004785202803215195446842905519099292734692865010019895451388001`. An at-most-100-second local GMP-ECM run, limited to 24 curves at `B1=100000`, split this into four prime factors. The [stock exact replay](H24Factors.py) verifies the remainder and full `σ(42409^24)` independently, by multiplying all factors and proving each using deterministic 64-bit tests or the [offline ECPP chain](H24OwnerRegistry.json). Replay does not require ECM or PARI.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H24Factors.py
```

[Emitter-specific pricing](H24Price.py) then gives exact named/nonlinear and named exterior emitter floors of **2569** and **2529**, respectively; those branches are impossible. The unnamed interior and unnamed exterior branches remain, with floors **2241** and **2202**. The factorization does not close the original cell. The [receipt](H24PriceReceipt.json) is checked with:

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H24Price.py --check
```
