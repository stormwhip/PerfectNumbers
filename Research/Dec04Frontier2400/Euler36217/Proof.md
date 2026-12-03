# Exact Euler exponent 217 at two conditional heights of (3,6)

**Exact Euler exponent 217 is excluded at both `h=102` and `h=108`** under the canonical prefix `(3,6),(1093,2),(398581,h)`. Stock V22 verifies all 20 remaining bases (12 and 8, respectively; see the [receipt](Receipt.jsonl)). This leaves all other Euler exponents and both containing height branches unchanged; it does not close the canonical key or improve an exponent cap.

The [stock census](../../ProofTreeV22/Euler36Lower.py) derives and checks the finite domain and its previous exclusions. Both historical packets passed a fresh cold replay (exit 0). The SHA-256 of the [prior packet](../../ProofTreeV22/Certificates/Euler36Next.json) is checked over LF-normalized bytes. The scoped [replay](Replay.py) takes exactly these `kind=open` residues:

| `h` | Historical census | Historical exclusions | Prior residual `q` |
|---:|---:|---:|:---|
| 102 | 39 | 27 | 73, 157, 193, 229, 277, 313, 397, 409, 421, 457, 541, 577 |
| 108 | 27 | 19 | 73, 157, 193, 229, 277, 313, 397, 409 |

The `q=5` cell at each height is already excluded by the frozen historical Fermat cap and receives no new credit. No exclusions from other Euler exponent levels, including 185, 189 or 225, are used or counted here.

Each new certificate has precisely the same three fixed rows, the exact Euler row `(q,217)`, and the existing canonical forbidden bases `7,11,13,19,31`. Factoring portions of `σ(q^217)=(q+1)Φ₁₀₉(q)Φ₂₁₈(q)` and gathering archived donor hints are discovery operations only. Every factor used in a proof is checked by stock V22, including proof-grade offline ECPP for large subjects. Unresolved producer trees are not certificates. Cold V22 replay took 17.714 seconds and checked 115 closed leaves, including two forest leaves. A second run matched the complete receipt. The largest of 18 registry subjects is 284 digits.

```text
python -I -S -B -X int_max_str_digits=0 Research/ProofTreeV22/Euler36Lower.py
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Euler36217/Replay.py
```
