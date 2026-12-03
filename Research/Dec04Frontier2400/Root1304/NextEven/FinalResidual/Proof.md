# Complete first fiber `(13,4):166`

The [checker](Check.py) recomputes the original [partial split](../Split166.json) and the separate [K4 forest](../ResidualA6Z1K4/Forest.json). It reconstructs exact paths for the only three remaining cells and closes them with the [new packet](Packet.json). Here `A=17524520117257100848430454128587`, `Z=1401893420449242755720400276112069`, `K=33549059558432987`, and `L=4172622425263009186106182733041711389110509850711870432006207161`. All three cells have exact `v_A=6` under the same canonical first fiber. No evolving parent receipt or donor search is used for acceptance.

| Exact residual cell | Roots | Owner edges | Base-10 floor |
|---|---:|---:|---:|
| `v_Z=1, v_K=6` | 4 | 7 | 2418 |
| `v_Z=2, v_L=1` | 5 | 32 | 2410 |
| `v_Z=2, v_L=2` | 3 | 12 | 2426 |

Two independent integer recurrences agree on each strict bound greater than `10^2400`. The new packet embeds ten ECPP chains. The [receipt](Receipt.json) verifies the exhaustive composition: first fiber 166 is closed, but no key or shard is claimed. The [tests](Tests.py) cover the exact union, an omitted live cell, and a weakened numerical witness.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/NextEven/FinalResidual/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/NextEven/FinalResidual/Tests.py -v
```
