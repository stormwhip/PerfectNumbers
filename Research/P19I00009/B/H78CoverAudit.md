# Independent h78 exact owner-prefix binding

[Audit78Cover.py](Audit78Cover.py) recomputes every split of the hash-pinned [h78 parent](Packets/H78Graft.json.gz) from integer identities, without importing the owner-spectrum calculation as its proof mechanism. It checks Euler shape, partial abundance, 2-adic stripping, every exact receiving capacity, the actual unmet part, and the inclusive affordability boundary. It authenticates each split prime, confirms it divides the parent's unmet part, and compares the complete compatible height set with the exact child-key set.

The root owner `854308671269` enters at valuation at least one. Raw heights are `1..55`; the strict raw tail begins at 56. Exactly these 20 children survive the immediate shape/size/capacity rules:

```text
1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26
```

For example, at root-owner height 12, `17970716453` has raw heights `1..37`, strict raw tail 38, and exact compatible heights `1,2,4,5,6,8,9,10,12,13,14,16,17,18`. The tool reports all 12 such secondary spectra and checks all 33 nested splits. It then replays the existing strict leaf mechanisms via [PriceGraft78.py](PriceGraft78.py), independently projects the 30 marked open-prefix replacements, and requires identical output from both projections. This proves that the price predecessor's opening set is **exactly** the five whole owner heights `{2,4,6,8,10}` in the original h78 cell, before applying further disjoint owner-height proofs. No scope is inferred from a decimal floor or from an unverified producer count.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Audit78Cover.py
```
