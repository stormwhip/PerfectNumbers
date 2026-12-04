# Bounded factorization of σ(42409^20)

This packet touches only the historically admitted `f=18,h=20` second cell, and verifies the support against the reconstructed original 53-cell ledger. The user-suggested alternatives `h=42,44` were not pursued: 42 already has a historical named-owner exclusion and 44 is outside the admitted `f=18` second cell list. Composite index `21` makes `h=20` a useful cheap factorization attempt; after trial division its only composite cofactor had 53 digits.

| Factor | Exact verified factorization |
|---|---|
| `Φ₃(42409)` | `3·13·223·206803` |
| `Φ₇(42409)` | `43·2890091·34695907·1349274194381` |
| `Φ₂₁(42409)` | `421·80390373593831796499040533647659770831647312206677021` |

The [offline verifier](F18H20Factors.py) checks all supplied named factors by the repository's deterministic 64-bit primality routine; it reconstructs the cyclotomic block product and the geometric sum directly and checks the 53-digit cofactor's exact base-2 Fermat compositeness witness. This is **not** a complete factorization until that cofactor is split. A bounded local ECM pass (90 curves, `B1=20,000`, `B2=200,000`) found no factor. The independent local quadratic-sieve fallback was stopped at about 141 CPU seconds without a factor. These discovery limits are not assertions about the least prime factor. No new paid price, second-cell exclusion, or ledger change is inferred.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/D/F18H20Factors.py
```
