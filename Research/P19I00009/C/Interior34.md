# f18.h34: exact interior linear Euler restrictions

**The original cell is still open.** This is root arithmetic, independent of V22 leaf grafts. With the authenticated exact three-row state `19^30,T^18,S^34` and the stated named-owner list, the [stock exact rebate ledger](../D/Linear.py) bounds every nonlinear Euler or named Euler situation above `10^2558`. Exterior linear Euler is not treated by this packet.

For the remaining unnamed interior linear Euler `q`, remove fixed and named bases from the fixed outputs. The resulting blocks are the peeled `Φ19(T), Φ5(S), Φ7(S), Φ35(S)`; their product is exactly the anonymous compulsory output, and they are pairwise coprime. None retains a prime dividing its cyclotomic index. A prime divisor of a block of index `d` therefore has exact order `d` in its defining base, so all divisors of the block are `1 mod 2d`. The additional Euler condition requires `q=1 mod 4`, while the return `M=T^j S^v` gives `q=-1 mod M`. The cofactor `Z/q` in its block `Z` has class `−Z mod M` and also `1 mod 2d`.

Write `raw` for the fixed-and-ordinary price ledger before the linear Euler refund. The refund is at most `M²/q`, so `q ≤ floor(B M²/raw)`, in addition to `q ≤ Z`, `q ≥ max(3,2M−1)`. The cofactor interval is inclusive. The verifier chooses the shorter of the two finite exact CRT progressions; it checks actual division in each short interval, retaining a probable prime as open. Any long interval is kept as open, not a negative result.

All three peeled `S` blocks fail even the initial window bound. Thus any unnamed interior linear Euler prime divides the 686-digit peeled `Φ19(T)` and satisfies `q=1 mod 38`. In the matched anonymous interior input, 151 return pairs pass the initial positive-cofactor condition. The exact CRT pass plus bounded division removes nine (61,905 tested progression values and zero retained candidates), leaving **142**. The nine are `(1,29),(1,30),(2,21),(3,13),(4,4),(4,5),(5,32),(6,24),(8,7)`. These are exclusions only of the interior alternative, not of exterior alternatives with the same returns. The short initial conditions here are for the peeled named-owner scope; the 151 is not the 154 from the older unpeeled projection.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Interior34.py --check
```

[Exact receipt](Interior34Receipt.json). The shortest open CRT range at the default cutoff has 792,291 terms, but the largest has more than `10^111`. Direct finite scanning cannot finish the cell at the present bounds. A useful follow-up is factoring or strengthening pricing for the anonymous `Φ19(T)` block before attempting longer windows; the exterior alternative also needs a separate disjoint-reserve argument.
