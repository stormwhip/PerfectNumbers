# f18.h34: named versus anonymous exterior linear emitter

This packet treats the exact original root `19^30,T^18,S^34`, and complements the separate [interior linear packet](Interior34.md). Here the Euler prime `q` has exponent 1 and lies outside fixed outputs. Then its unique nonfixed emitter is ordinary; the bounds are split by whether that emitter is named, touches one peeled compulsory output block, or is disjoint from all such blocks. A low-priced unnamed ordinary row is retained by the generic refund bank, so there is no generic claimant charged a second time.

The [checker](Exterior34.py) validates that the anonymous blocks are pairwise coprime and multiply to exactly the anonymous part of the fixed output. Each anonymous emitter, a power of a single prime, can touch at most one block. Every other block must be paid separately, including a minimum extra ordinary parity factor for each nonsquare. The cofactor test for a named emitter is based on its actual affordable even-height column: if stripped `Z=σ(r^e)` is divisible by `q`, the positive cofactor is `−Z mod M` for exact Euler return `M`. This branch pays the input above the compulsory multiplicity at the actual height, the individually cheapest extra input at the other named owners, and every anonymous parity top-up. The named emitter replaces just its own priced ordinary minimum.

For the anonymous branch let `W` be the emitter input and `U` the paid-off input budget for `q W`. The exact emitter return `H` divides `Y/M`. Independently impose `qH<3W/2` and the joint price `N>raw⋅2q²/(3M²H)`. Combining each with the respective input or total bound gives simultaneous quadratic ceilings on `q`; all comparisons are integer. The old single-row cap and the weaker joint cap are retained as enclosing limits. Left and right endpoints are aligned to odd Euler multipliers coprime to `T S`.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior34.py --check
```

[Exact result](Exterior34Receipt.json): the matched 408 exterior return pairs drop to **350**, with **58** exclusions. The named emitter branch is exhausted. Anonymous branch counts (overlapping) are 350 for the large `Φ19(T)` block, 49 for `Φ5(S)`, 98 for `Φ35(S)`, and 44 disjoint from all three. The separate parity factors used are 10001, 3571 and 10001, respectively. Some multiplier ranges are very short, but the largest width has 133 decimal digits.

No primality test or native tree scan is used. This packet does not exclude any interior coordinate or assert an original-cell closure.
