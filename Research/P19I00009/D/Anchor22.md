# Anchor 22, `47^2`: partial allocation exclusions

This follows the [four-target disjoint reserve](H6.md) but prices `(S,A,T)` only: 47 is fixed and retains its exact capacity constraint, not priced as a large target. The nominal historical h6 original tuple is checked against the LF-normalized frozen receipt root. The unavoidable named owners are `3,13,37,43,61`. There are two pairwise coprime remaining fixed blocks (lengths 433 and 365 digits), with all prime factors of exact respective orders 7 and 23 after the frozen known-prime strip. An emitter can overlap at most one of them.

The named Euler / unnamed nonlinear strict price floor is 2471. Internal anonymous linear block/return pairs shrink **69→61**. Exterior anonymous linear allocation windows shrink **243→190** by pricing, then **to 188** by complete base-2 Fermat exclusion of the two short windows `(2,21,0)` and `(4,12,0)`. They are separate alternatives, not 61+190 exclusive values of a single coordinate. The [receipt](Anchor22Receipt.json) gives every exterior window; the widest remains far too large for bounded enumeration. This is only a reduction inside the exact original tuple, not a closure.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/D/Anchor22.py --check
```
