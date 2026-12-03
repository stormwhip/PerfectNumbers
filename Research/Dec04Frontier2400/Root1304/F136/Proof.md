# Partial exact first fiber `(13,4):136`

For an odd perfect number `N ≤ 10^2400` with canonical root 13 and exact `30941^136`, the [offline checker](Check.py) proves that `1097`, `3320566819`, `92415556026500867`, and `Q=130499706228654658170271427` are distinct prime divisors of `σ(30941^136)`, each with multiplicity one in that output. The 556-digit quotient is not interpreted as prime. The [packet](Packet.json) includes ECPP for the pivot and one other large prime.

The exact `v_Q` domain is `{6,10,12,16,18,22}`, with one prepaid copy in the compulsory product and bare monotone tail 46. Only the three previously priced high values are certified here:

| Exact `v_Q` | Roots | Owner edges | Base-10 floor |
|---:|---:|---:|---:|
| 16 | 6 | 0 | 3457 |
| 18 | 8 | 8 | 2446 |
| 22 | 5 | 0 | 2522 |

Two integer recurrences agree strictly above `10^2400`. The [pinned receipt](Receipt.json) records exactly three residual values `{6,10,12}`. No additional searches at those values were attempted in this packaging pass. The first fiber and key remain open; no shard credit is claimed. The [tests](Tests.py) cover the full domain, the exact residual, an invalid child and removal of all witnesses.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F136/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F136/Tests.py -v
```
