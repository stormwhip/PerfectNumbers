# Bounded local ECM at exact f18/h22

This is a single-output factor experiment at `f=18,h=22`, not a price replay or an exclusion. The 102-digit geometric sum previously reported as composite by a trial limit of `10^7` factors as

```text
sigma(42409^22) = 529193412122147
                * 1203573216821761089575156795439345424609015400672839178835237135728997529610332826098453.
```

A local ECM batch (`B1=30,000`, `B2=300,000`, first seed `182200`) rediscovered the first factor in 2.17 CPU seconds. It is **already** an existing named owner in C's h22 study, so there is no new owner. Using only the remaining composite as input, 17 batches of ten curves (`B1=70,000`, `B2=700,000`, seeds `182300..182316`) produced no factor and stopped at 85.55 CPU seconds. Both passes together used under 100 CPU seconds. The bounded run does not prove any least-factor claim.

The [offline verifier](F18H22Factors.py) independently reproduces the integer product, authenticates the 15-digit prime with the existing deterministic 64-bit checker, and verifies a base-2 Fermat compositeness witness for the 88-digit complement. No complete factorization, paid-price improvement, or new closure is claimed.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/D/F18H22Factors.py
```
