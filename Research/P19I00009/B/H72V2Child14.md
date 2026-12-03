# h72 primary height two: secondary height 14 excluded

[H72V2Child14.py](H72V2Child14.py) regenerates the [exact compulsory split](H72V2Split.md) for `Q=40043070799` and selects exact height 14. The [FactorDB discovery record](https://factordb.com/index.php?id=1100000015422540665) supplied ten factors of `σ(Q^14)`: `3, 7, 31, 41, 571, 1291, 32251, 954221, 21621577, 33306941`. The replay independently checks deterministic primality of all ten and their product with the opaque cofactor against the full exact sigma. Each enters the pricing set only if it divides the recomputed fixed demand. No primality or complete-factorization claim is made for the opaque cofactor.

The simple mass reserve alone is inconclusive (decimal floor 2066). The reused exact three-target pricing and linear refund bound have decimal floors 2752 and 2441. Both rational bounds are strictly greater than `10^2400`, so exact secondary height 14 is excluded. This packet does not exclude any other height or the h72 cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child14.py
```
