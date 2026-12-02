# Three further outside-ordinary-emitter exclusions, not complete q^12 levels

Assume the ordinary emitter `r^h` has `r∤Z`, with the Euler prime `π` also exterior, and independently replay the [trillion roughness layer](<Q12PrimeExtensionProof.md>). As in [the exterior parity reserve](<Q12PrimeExtensionProof.md>), one odd-parity prime of the nonsquare `Z` costs at least `R+1`, disjoint from both π and the ordinary source. Let `t=(π+1)/(2·19^a q^j)` be positive odd and coprime to `19q`, and `ℓ(t)=2·19^a q^j·t−1`. A true exterior emitter requires

```text
X·Z·ℓ(t)·ceil(2ℓ(t)/3)·(R+1) ≤ B.
```

This inequality **does not charge** `t` as a new prime support; `t` might overlap the exterior ordinary emitter when its prime base is unknown. It only raises the actual Euler factor and mandatory source mass. The left side is monotone in positive integer `t`. For `j=7` and `a=36,35,34`, the greatest possible `t` are respectively `1,34,655`. After imposing exact oddness and valuation coprimality, all `1,16,311` candidate integers π, respectively, fail a direct exact base-2 Fermat test. No primality heuristic or incomplete truncation is used.

```text
python -I -S -B -X int_max_str_digits=0 VerifyQ12ExteriorTiny.py --repo <frozen-checkout>
```

New deps: [VerifyQ12ExteriorTiny.py](<VerifyQ12ExteriorTiny.py>) and [Q12ExternalPaid.py](<Q12ExternalPaid.py>), plus existing q^12 helpers. The stock Python cold run exited 0. The exterior ordinary source remains necessary-eligible in **74** levels: 40 for `j=6,a=7..46` and 34 for `j=7,a=0..33`. These three levels still allow an internal ordinary source. They do not increase the count of full `(a,j)` exclusions or close a fibre, key or shard.
