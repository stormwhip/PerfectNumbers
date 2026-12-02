# Shared row certificates for the q^10 projection

Baseline is `adbccdcd` (PR #26). The published all-Euler exclusions for `(19,46), v_q=10` grow by 160 exact cells. The projection is `1534 = 469 baseline + 160 added + 905 open`. The complete rows are `f=14,18,20`, and the first fiber `v_q=10` remains open. Counts are measured against the published baseline. Some f=16 cells appeared in local scouting records.

| f | Open in PR #26 | Additional exact exclusions | Remain |
|---:|---:|---:|---:|
| 2 | 191 | 18 | 173 |
| 4 | 172 | 29 | 143 |
| 6 | 169 | 55 | 114 |
| 8 | 145 | 30 | 115 |
| 10 | 147 | 11 | 136 |
| 12 | 131 | 9 | 122 |
| 16 | 110 | 8 | 102 |
| 14,18,20 | 0 | 0 | 0 |
| **Total** | **1065** | **160** | **905** |

## Shared arithmetic

Use the notation and exact projection of [Q10Proof.md](Q10Proof.md). For fixed `f`, write `X = 19^46 q^10 A10^f` and let `h = v_23(N)`. Every necessary `h` is positive and even. For a class `d | h+1` and `h >= H`, the odd integer

```
S = sigma(X) * sigma(23^(d-1))
```

divides `N`. The divisibility follows from `d | h+1`, multiplicativity, and `sigma(N)=2N`. If `S` overflows a fixed valuation or contains a canonically forbidden prime, the entire class is impossible. Otherwise, strip the fixed primes from `S` to get `D`; then `X*D | N`. Keep `23` as a compulsory root with lower exponent `max(H, v_23(D))`, and retain any other certified roots dividing `D`. The common support and Euler constraints apply throughout the class.

For each retained root `p` and allowed exponent `e`, pay `p^e` and the part of the odd divisor sum of `p^e` outside the support of `X*D`. Remove the initial root powers from `X*D` before multiplying these costs. The full product of outside contributions divides the appropriate odd part of `sigma(N)`, including when several roots emit powers of the same outside prime. Minimize separately over ordinary and Euler exponents and allow at most one Euler root. The finite search may use `p^e` as the lower bound for every unscanned tail exponent at least `e`. The verifier replays this bound both with the frozen forest recurrence and with a separate zero-edge integer implementation. Acceptance requires the integer bound to exceed `10^2400` strictly.

Since `h` is even and `d` is odd, `h+1` divisible by `d` gives `h = d-1 mod 2d`. The two replays can enforce this progression at root 23. To apply the parity bound, let `U` be the part of `D` outside the retained roots. When `U = 3 mod 4`, at least one prime `p = 3 mod 4` has odd valuation in `U`. Such a prime has an even exponent in `N`, so one extra copy of `p` is compulsory. This contribution is disjoint from the retained roots and from all outgoing parts priced by the recurrence, since those parts are stripped of the whole support of `X*D`. The verifier tries every prime `3 mod 4` through 8192, using the least one with odd valuation in `U` or using 8193 as a lower bound if none is found.

The f=6 suffix uses `h >= 262` and roots `23`, `1053179` and the 88-digit prime already certified in the f=20 packet. The latter two multiply to `sigma(A10^6)`, which divides `sigma(A10^20)`. This single certificate covers 52 projected cells, of which 39 were open in PR #26. At f=20, the shared suffix `h >= 6` covers 100 of the 102 previously resolved cells. The class `d=5, h>=4` replays `h=4`. The existing full support certificate covers `h=2`.

## Replay and timing

From the repository root:

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/NineteenDomains/VerifyQ10Row.py --check-receipt Research/Dec02Frontier2400/NineteenDomains/Q10RowCoverage.json
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/NineteenDomains/VerifyQ10Row.py --without-parity --rows 6 8 20 --divisors 1 3 5 7 9 11 13 15 17 19 21 23 --benchmark
```

The first command reconstructs disjoint coverage against the pinned PR #26 packets and checks the exact [remaining and added exponents](Q10RowCoverage.json). With parity disabled, scanning odd divisors only through 101 reproduces 110 additional cells. Scanning all eligible odd divisors gives 153 additional cells with either the progression enabled or `--unrestricted`. The parity multiplier adds another seven. The second command measures one shared replay and a fresh replay of the same two integer bounds for every member, with cached primality checks. Previously the 52-cell f=6 suffix used 0.047 s shared CPU versus 2.922 s per-cell total, and the 100-cell f=20 suffix used 0.016 s versus 1.438 s. These times measure certificate replay after witness selection and factor certification. The extra prime chains are checked from [Q10RowPrimeChains.json](Q10RowPrimeChains.json).
