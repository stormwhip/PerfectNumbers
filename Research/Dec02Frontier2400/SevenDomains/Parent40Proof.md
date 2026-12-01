# Full closure of frozen parent `42,2,40` of canonical `(7,12)`

Assume an odd perfect number `N ≤ 10^2400` with exact rows `(7,12)`, `(16148168401,42)`, `(173,2)`, `(3,40)` and `19∤N` from the canonical key. The [frozen input](../../GeminiMorning2400/Key7x12/Residual4.json) marked this parent `null`. The [exact domain](Domains.json) proves `86950696619` is compulsory. Its first exponent `h` has a strict size tail `h ≥ 137`, and 104 of the 136 pre-tail values are rejected by exact arithmetic; Euler cannot be at this first pivot (`3 mod 4`). The 32 retained first exponents are accounted for without overlap:

| `h` | Closed by |
|---|---|
| `2,6,8,10,12,16,18,22` | [Nested40Exact](Nested40Exact.json.gz) |
| `4,14,20,24,26,28,30,32,34,36,38,40,42,44,46,48,50,52` | [SupportFamily40Exact](SupportFamily40Exact.json.gz) |
| `56` | [ForestWave6](ForestWave6.json.gz) |
| `58,62` | [ForestWave5](ForestWave5.json.gz) |
| `60` | [ForestWave4](ForestWave4.json.gz) |
| `64,66` | [Compact45](Compact45.json.gz) |

The direct support packet distinguishes exact presence or absence of the optional primes from `(11,13,17,23)`. Each possible mask either contradicts the exact size/abundancy inequalities or has a strict verified forest; compulsory primes are never treated as optional. The nested packet replays the strict size tail, pre-tail arithmetic pruning, and strict forests in each finite residual fiber:

| First `h` | Second strict tail starts at `k` | Finite arithmetic rejects | Strict forests |
|---|---:|---:|---:|
| 2 | 68 | 57 | 10 |
| 6 | 25 | 21 | 3 |
| 8 | 62 | 52 | 9 |
| 10 | 42 | 38 | 3 |
| 12 | 17 | 14 | 2 |
| 16 | 11 | 8 | 2 |
| 18 | 8 | 6 | 1 |
| 22 | 7 | 5 | 1 |

For `h=22`, the only second exponent after arithmetic pruning is Euler `k=1`; its strict forest also checks that case. No public factorization service, factoring software, or discovery artifact is used during acceptance.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyParent40.py
```

[VerifyParent40.py](VerifyParent40.py) recomputes the frozen arithmetic domain and verifies the exact 32-term union. SHA-256: [SupportFamily40Exact](SupportFamily40Exact.json.gz), `d54d1ef245920f1c7be8db39049e891b070201bce2e1c1825a8d254aaa8ac4d4`; [Nested40Exact](Nested40Exact.json.gz), `2535455149f8b3b6896bafcff38fc8fc0e3749ae4251cec7ad09211a2790333f`. This adds 26 top-level exclusions to the three-parent ledger. The combined domain has 317 of 1,069 obligations excluded and 752 retained (683 ordinary, 69 Euler), with four complete parents and 18 of the former 22 still open. The key and shard are not claimed closed.
