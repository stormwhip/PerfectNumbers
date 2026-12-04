# Positive-three cover at v3=52,58,60 and exact children of v3=66

The [checker](H1Positive66.py) independently strengthens the existing two-target price at `L=1601` for `(f,h)=(18,1)`. The Euler prime remains `42409^1`. The exact compulsory-five split is rebuilt for `v3=58,60`; it leaves 168 even heights on either layer before the sharpened price. For `v3=66` this module tests only the exact additional children `v5=6,10,12`, not the whole layer.

The checker authenticates `σ(3^58)=14425532687·489769993189671059` and `σ(3^60)=603901·105293313660391861035901`. For the large h60 factor, the arithmetic Pocklington witness is base 2, using the certified prime `419460012167869` dividing `q−1` and exceeding `sqrt(q)`. The support explicitly includes every such large factor, in addition to the complete support through four million and the certified exceptional factors from `σ(5^10)` and `σ(5^12)` when present.

Track all fixed-return capacities in the named receiver DP; keeping the minimum normalized input price for each exact combined vector cannot suppress a smaller completion. Anonymous output and its disjoint rough parity premiums restrict each named column's affordability, but are **not** multiplied into the normalized price. Similarly, the reduced exact budget applies to an unnamed candidate only when its base is coprime to the whole original carrier. If it overlaps the carrier it uses the weaker raw power cap instead.

For a positive 3-return `a` from an unnamed base `q≡1 mod 3`, the minimum height is `3^a−1`. Since `3^a | u+1`, the short divisor sum `σ(q^(3^a−1))` divides every compatible long sum `σ(q^u)`. Thus if the shortest sum oversupplies an exact fixed receiver or outputs into a proved absent prime, the entire corresponding `a` class is impossible. This screens the zero-T discount without requiring that the shortest exponent itself be a zero-T row. For unchecked positive-T rows use the inherited finite exceptional bases. Where both rebate treatments cover the same base, take their minimum, rather than their product, since a base can occupy just one row.

The exact [receipt](H1Positive66Receipt.json) excludes all 168 live `v5` at `v3=58` (minimum floor 2448) and all 168 live `v5` at `v3=60` (minimum floor 2522). The same calculation authenticates `σ(3^52)=107·24169·3747607031112307667`; it excludes all 137 live `v5` at `v3=52` (minimum floor 2436) in the separate [receipt](H1Positive4852Receipt.json). For exact `v3=66, v5=6,10,12`, respective floors are `2452,2481,2465`. These are exclusions under the strict `N≤10^2400` cutoff; the containing `(18,1)` is not certified here.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1Positive66.py --check
```

For integration, the [whole-layer binder](H1PositiveVerify.py) recomputes the original mandatory-five spectra and compares exact coordinate coverage for `52,58,60`. It also verifies the three isolated `v3=66` child exclusions. It does not rely on the incomplete `v3=48` result for any whole-layer cut.
