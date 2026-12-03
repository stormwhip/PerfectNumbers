# `(19,30):f2.h1` — two exact Euler-pivot children excluded

The [checker](Check.py) reconstructs the exact Euler exponent-one case and verifies `q+1=2·7·79231663810543·1368002308501049720943852205382042557991811143693371561411789`. The large factor's ECPP evidence is in the frozen parent registry; [FactorDB](https://factordb.com/index.php?id=1100000000127286242) is only provenance for the lookup, not an acceptance dependency. The large factor has nine exact arithmetic-live even heights 2–18 (strict raw tail 37). Native stock closed 14 and 18 with one terminal each; in the bounded 5,500-node probe, height 16 still had 1,068 open leaves. Exact remaining values are `{2,4,6,8,10,12,16}`. No complete second cell, first fiber, key, or shard is credited.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H1/Check.py
```
