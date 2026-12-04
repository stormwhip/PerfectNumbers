# Complete secondary factorization, f12/h26 (factor evidence only)

The exact key is `(19,30)`, first fiber `v_T=12`, second exponent `v_130027=26`. [H26Factors.py](H26Factors.py) checks all factors, the individual cyclotomic products of indices 3, 9 and 27, and the complete product reappearing in the fixed-row compulsory output. This is a factor certificate, **not a pricing, child, second-cell, first-fiber or shard closure**.

| Block | Exact factors |
|---|---|
| `Φ3(130027)` | `3 · 7² · 829 · 138739` |
| `Φ9(130027)` | `3 · 37 · 42003469 · 10191858769 · 101704394863` |
| `Φ27(130027)` | `3 · 1449429361360993 · 25958850469752537310073559634216717897834473395192746299584905312022821360183` |

The `Φ9` residual was split by bounded PARI. The only ECM target was the 92-digit `Φ27(130027)/3`, with limit 45 curves, `B1=100000`, 130-second time cap. ECM found the 16-digit factor; the complementary 77-digit prime is authenticated by the packed [stock-format ECPP chain](H26Registry.json). All other factors are certified by deterministic stock 64-bit primality testing. No search hints, ECM binary, or PARI are needed for replay. Higher candidate residuals h44, h50, h54, h64 reached 117, 161, 202 and 229 digits, respectively, after stripping frozen factors and inexpensive discovered factors; they were not submitted to ECM.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/F/H26Factors.py
```

This replay exited zero and independently checks `floor10(X,D,XD)=(631,588,1220)` in the exact state. Named-owner pricing, if attempted later, must still account for an eligible named Euler base exactly once and close the full inherited child scope.
