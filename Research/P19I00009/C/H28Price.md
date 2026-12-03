# f18.h28: exact secondary factors and Euler role bounds

The three [listed factors](H28PriceReceipt.json) multiply exactly to `σ(42409^28)`. Stock deterministic 64-bit primality and the [bundled offline ECPP chains](H28Registry.json) authenticate them. PARI was used to produce the chains, not to verify them. The [exact role calculation](H28Price.py) independently verifies the product and all certificates, then reuses the named/anonymous [emitter ledger](../D/Linear.py).

Named or nonlinear Euler situations have lower-bound floor **2584**, and the named exterior emitter alternative has floor **2585**; both are excluded. The two anonymous positions remain: interior **2331**, exterior **2284**. This is no whole-cell closure and no candidate or native tree scan was run.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H28Price.py --check
```
