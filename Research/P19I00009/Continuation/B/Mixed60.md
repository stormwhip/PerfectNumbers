# h60 mixed mandatory-owner cuts

The original cell is `(12,60)`, exact fixed key exponent `v19=30`, cutoff `10^2400`; root receiver prime `S=130027`. [Mixed60.py](Mixed60.py) checks the two branches below of the compulsory `P=854308671269` split. The secondary owners are authenticated by the existing offline witnesses for `σ(P^6)` and `σ(P^8)`, and each is checked to divide the exact unpaid demand. No new bans or assumed primality of cofactors are used.

| `v_P` | Mandatory secondary owner | Exact spectrum | New excluded heights | Remaining |
|---:|---|---|---|---|
| 6 | `871207608053770672186963075373932247187645768110911` | `2,4,6` | `4,6` | `2` |
| 8 | `45235464401387197426890170664283552147` | `2,4,6,8` | `4,6,8` | `2` |

The two height-four cuts use three-target pricing `(T,S,P)`, with named/nonlinear floor 2754 and 2811. The other three use paired `(T,S)` pricing, with floors 2745, 2751, and 2805. Each cut has empty interior and exterior linear Euler projections. The known secondary output factors are individually rechecked, but incomplete sigma factorizations are left anonymous. Exact lower abundance and size reserve alone did not prove any of the seven mixed rows.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Mixed60.py --accepted
```

The independent replay exited zero and printed both ordered exact splits and the singleton complements. The original h60 cell and both of its primary heights `6,8` remain open under this packet.
