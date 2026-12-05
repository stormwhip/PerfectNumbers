# f12/h54: exact cover except (L,M)=(2,2)

The [scoped checker](H54Tight.py) replays the original h54 cell and its first compulsory `L=1533581097468486062252155831669`, with exact spectrum `[1,2,4,5,6,8,9,10,12,13,14]` and first raw unaffordable height 31. It replays all ten original heights except 2. At `L=2`, it authenticates all seven factors of `σ(L²)` including `M=829663883279532668722402777` using a [local certificate](H54NestedPrimes.json). The complete factor list was first found via [a read-only lookup](https://factordb.com/index.php?id=1100000000961343439); the checker authenticates each factor and recomputes the product. `M` has unpaid valuation one, independently the same exact spectrum, and first raw unaffordable height 31. Every one of its heights except 2 is excluded.

Fixed-Euler heights use exact ordinary prices. All-even heights use the independently bounded [anonymous bank](../B/TightBank.py), [exact prime rejection filter](../B/PrimeFilter.py), and the [role-separated exterior projection](../B/Carrier.py), with CRT replay only when nonempty. In the original `L=4` leaf, three carriers needed respectively 19342, 4326 and 670 lifted CRT classes; all three checks finished with zero survivors. At `L=2,M=4`, all role sets are already empty. No historical whole-cell closure or external factor status is assumed by this phase.

The exact complement is only `(L,M)=(2,2)`. Its three-receiver projection has no interior or named exterior window, but still 1013 free windows and merged anonymous carrier envelope counts `[1034,859,454]`. The 43-digit composite remainder of `σ(M²)` is not assumed prime. Thus **h54 remains open**.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H54Tight.py --check
```
