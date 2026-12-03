# Original f18.h13 closed by a two-height ordinary owner split

This proves the exact root `19^30,T^18,42409^13` impossible at `N≤10^2400`, without any native tree. The height 13 fixes the sole Euler prime at `42409`. The [exact abundancy check](FixedEuler.py) proves `3 ∤ N` on this root. The [owner census](H13Owners.py) authenticates every prime in the full secondary output `σ(42409^13)`, enumerates every affordable even height of every named owner, and keeps only heights whose sigma respects both the ban on 3 and the fixed-prime valuation capacities.

For each named owner, the census takes the exact minimum of `W/H²`, where `W` is its input and `H` its complete return to `T,S`. These minima replace their own generic charges, with the [exhaustive generic rebate bank](../../Dec04Frontier2400/Root1930/LeadCells/PairedPrice.py) retaining charges for all other rows. Replacing each minimum in turn by the bound of an actual height leaves the mandatory `Q=108968620845142283` only the exact heights **2 or 4**. The unsplit lower-bound floor 2343 is not itself a contradiction. The [census receipt](H13OwnersReceipt.json) retains the complete per-owner necessary height sets.

The [split verifier](H13Split.py) recomputes the mandatory height set, then independently authenticates the full `σ(Q²)` and `σ(Q⁴)` factorizations using the stock deterministic 64-bit test and the bundled [offline ECPP certificates](H13OwnerRegistry.json). Discovery used local PARI and one short GMP-ECM pass only on the height-four remainder. These tools are not needed for verification. The verifier rebuilds each exact seed, incorporates the new mandatory factors, and reprices all ordinary heights with the fixed Euler prime and ban on 3. Exact integer/rational calculations give branch lower bounds above `10^2479` and `10^2554`, respectively. Both branches close, hence the **original** `f18.h13` cell closes. No closure is claimed for `h=1`, `h=9` or the shard.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H13Split.py --check
```

[Exact two-branch receipt](H13SplitReceipt.json).
