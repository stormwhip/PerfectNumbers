# Exact Euler exponent 213 at two conditional heights of (3,6)

**Exact Euler exponent 213 is excluded at both `h=102` and `h=108`** for the canonical prefix `(3,6),(1093,2),(398581,h)`. Stock V22 verifies all **27** remaining bases (16 and 11, respectively), with no residual at either conditional height. This does not address other Euler exponents, close either containing height branch or the key, or imply an improved cap.

The [stock census](../../ProofTreeV22/Euler36Lower.py) derives the finite domain and checks earlier contradictions. It cold-replayed both packets with exit 0 immediately before this scoped run. Its [prior packet](../../ProofTreeV22/Certificates/Euler36Next.json) is checked against the original LF-normalized SHA-256. The unchanged starting residual is:

| `h` | Historical census | Historical exclusions | Prior residual `q` |
|---:|---:|---:|:---|
| 102 | 45 | 29 | 73, 157, 193, 229, 277, 313, 397, 409, 421, 457, 541, 577, 613, 661, 673, 709 |
| 108 | 29 | 18 | 73, 157, 193, 229, 277, 313, 397, 409, 421, 457, 541 |

The historical `q=5` cells were proved via the Fermat cap and receive no new credit. No proof data from other Euler exponents is used by this packet.

Each new certificate fixes the three ordinary rows, the exact Euler row `(q,213)`, and canonical bans `7,11,13,19,31`. Factoring portions of `σ(q^213)=(q+1)Φ₁₀₇(q)Φ₂₁₄(q)` and using archived donors are discovery operations only. The stock [replay](Replay.py) requires all 27 trees and verifies every tree from exact arithmetic and offline ECPP. The [receipt](Receipt.jsonl) records 66 checked closed leaves, including one forest leaf, and an empty residual at each height. The offline registry contains 17 ECPP subjects, up to 247 digits.

```text
python -I -S -B -X int_max_str_digits=0 Research/ProofTreeV22/Euler36Lower.py
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Euler36213/Replay.py
```
