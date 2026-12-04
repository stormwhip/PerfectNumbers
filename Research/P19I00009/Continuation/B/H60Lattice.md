# h60 P2/Q8: complete secondary exclusion by quadratic divisor certificates

The [tertiary price checker](Tertiary60.py) and [carrier checker](Tertiary60Carrier.py) leave exactly heights 2 and 6 for compulsory `R=3531409562053` under `[f,h,v_P,v_Q]=[12,60,2,8]`. For either height the supplementary [checker](H60Lattice.py) replays all roles and regenerates the same 18 reciprocal windows, all in the compulsory exterior carrier for `Φ13(T)`. It checks completeness and equality between each retained window list and the carrier's count, so an over-limit or truncated scan cannot enter the lattice verifier.

For a potential factor `r | Z`, where `Z` is the exact peeled block, the two complementary progressions for `r` and `Z/r` are both pinned modulo the carrier CRT modulus `m`. At least one factor is at least `ceil(sqrt(Z))`. Both such progression portions are covered by 560 disjoint bands (`g + m y`, `0 ≤ y ≤ X`) in each height replay. With `a = g/m mod Z`, any divisor represented in a band divides `y+a`. The recorded integer polynomial `c+b y+k y²` has `(c-b a+k a²) mod Z=0`, hence the divisor divides its value, while the exact coefficient bound `|c|+|b|X+|k|X²<g` implies the value must be zero. Exhaustive discriminant and integer-root checks admit no candidate integer root in any band. This is the same larger-factor criterion as the [h14 quadratic verifier](../C/H14Lattice.py); B keeps its proof check independent of C's incompatible case-specific imports.

The [coefficient fixture](H60LatticePolys.json) is only a witness. Nonzero polynomials, ideal congruence, strict norm, all integral roots, and exact runtime scope are verified without a lattice reduction library. The optional discovery mode uses integer-only three-dimensional lattice reduction. The cold proof does not import or run the discovery code.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Tertiary60.py --accepted
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Tertiary60Carrier.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/H60Lattice.py --check
```

After these exact disjoint cuts, `v_Q=8` is excluded. The only remaining h60 primary height is still `v_P=2`; its remaining secondary heights are **2 and 4**. This is not a whole h60 exclusion.
