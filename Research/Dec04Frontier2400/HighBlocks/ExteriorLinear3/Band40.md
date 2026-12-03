# Complete mixed-cofactor band from 4·10^25 to the analytic cap

Under exactly the [small exterior zero-return emitter origin hypotheses](Proof.md), **`q<4·10^25`**. The new [cold replay](Band40.py) covers the closed band `4·10^25≤q≤50146455740326778648860674`, disjoint from the [pure-output bands](PureAnalytic.md) above it. No whole origin, key, or shard is claimed closed.

The [cofactor proof](Cofactor.md) guarantees prime length and gives only `σ(r^h)=q` or `σ(r^4)=5q` with `r≡1 mod 5`. The [integer census](Band40Count.py) takes each permitted length and bisects both the output and joint-size envelopes. It enumerates every odd base with the prescribed cofactor residue, then checks prime ownership, exact scope and strong compositeness witnesses. The results are:

| Cofactor | Odd size- and residue-feasible bases | Exact scoped rows | Composite by witness | Large satellite | Smooth small satellites |
|---:|---:|---:|---:|---:|---:|
| 1 | 73,474 | 4,691 | 4,302 | 381 | 8 |
| 5 | 21,866 | 1,229 | 1,103 | 122 | 4 |
| Total | 95,340 | 5,920 | 5,405 | 503 | 12 |

Every strong-test survivor is excluded by a disjoint price from `(q+1)/2`; no survivor is accepted as prime merely on the basis of a strong-test pass. Large satellites are proved prime deterministically or by recursive Pocklington and lie outside the internal reserve and small premium. For smooth rows, the complete factorization is verified and the entire leave-one-out premium is dropped before charging those small owners. The checker takes their exact ordinary net minimum over all affordable even exponents and allows a refund below one. The prime 5 forced by the exception is **not separately charged**; if 5 is among the Euler children in a smooth row, it is counted at most once from that output.

The [ledger](Band40Ledger.json) is SHA-256 pinned at `1a23675a73b95959f0ebf0decd68c05572a78185f48ce2b478310960be68f3fd` after LF normalization. The checker verifies every ledger row and exact equality with its independently rebuilt survivor set.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band40.py
```
