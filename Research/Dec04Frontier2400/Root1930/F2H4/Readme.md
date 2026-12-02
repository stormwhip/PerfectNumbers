# `(19,30):f2.h4` — two exact high children excluded

[FactorDB](https://factordb.com/index.php?id=1100000000438472687) suggested `121350421711` and `147136328051` in the odd output of the exact second prime to height four. The [checking script](Check.py) proves both are prime and divide that output exactly once, without any online dependency. It does not assert the residual quotient is prime. The exact domain for `v_147136328051` is the even exponents 2–74; the raw size tail starts at 152. Stock V22 proves the two exact children 72 and 74 with 34 and one terminal leaves. Height 70 remains unresolved in the bounded producer (228 open at 7,000 nodes). The precise remaining domain is the 35 even exponents 2–70; this is **not** a second-cell exclusion.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H4/Check.py
```
