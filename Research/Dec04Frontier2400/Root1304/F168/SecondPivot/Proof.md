# Complete first fiber `(13,4):168`

Under `N ≤ 10^2400` and canonical root 13 (`19,7,11,31 ∤ N`), this packet closes `v_30941(N)=168`. It composes the first split on `P=587062252516880486410662191647` with the new exact split on `T=10068227440673533`. The [offline checker](Check.py) reruns the frozen F168 partition: 12 directly incompatible even valuations of `P`, two certified [10](../E10.v22) and [12](../E12.v22) stock leaves, and the single remaining **exact** valuation `v_P=6`. It does not read the evolving aggregate Root1304 receipt.

With fixed `13^4`, `30941^168`, `P^6`, the exact divisor output forces the certified prime `T`; one copy is already included in the compulsory residual `D`. The replay checks the bare size bound `XD·T^(h−1)` at `h=36` and `37`: it exceeds `10^2400` starting at 37. Under the exact arithmetic and Euler checks, the direct domain is `{2,6,8,10,12,16,18}`. The [local split packet](Split.json) gives seven strict zero-owner-edge forests:

| `v_T(N)` | Forced prime roots | Base-10 floor |
|---:|---:|---:|
| 2 | 12 | 2415 |
| 6 | 15 | 2745 |
| 8 | 14 | 2699 |
| 10 | 10 | 2622 |
| 12 | 17 | 3817 |
| 16 | 11 | 2789 |
| 18 | 11 | 3083 |

Each root is prime and actually divides the regenerated compulsory output. Ten distinct large root subjects have embedded ECPP chains; the independent integer recurrences must agree on a bound **strictly above** `10^2400`. No new key or shard is claimed. The [receipt](Receipt.json) pins the local packet and inherited exact partition. [Probe.py](Probe.py) is discovery-only and not used for acceptance.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F168/SecondPivot/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F168/SecondPivot/Tests.py -v
```

[Tests](Tests.py) check exact composition, verify that omitting a directly compatible child loses all first-fiber credit, and reject a tampered size witness with its forced roots removed.
