# Bounded disjoint-reserve sweep: anchor 22, remaining exact 47 heights

The previous [x2 result](Anchor22.md) did not close that original tuple. This sweep applies the same certified disjoint-emitter reserve to every remaining `x∈{4,6,8,10,12}` in the frozen anchor-22 list. The exact `σ(47^x)` factorization is verified by multiplication, its factors by the deterministic primality registry, and all named factors are removed before computing the anonymous fixed-output blocks. The replay checks the product and pairwise coprimality of the peeled nonunit blocks; these are confined to the two same-order blocks of orders 7 and 23. Every size and return comparison is integer or rational. Short exterior windows are tested through every odd multiplier if the inclusive endpoint difference is at most 5000. No absence beyond this explicit budget is inferred.

For `x=4` a new exact support lemma uses unavoidable primes `3,11,13,31,43,14621`. Taking the minimum abundancy over all possible single Euler locations (including exterior, or no location in the tested subset) shows that any one of `5,7,17,23,29` would make abundancy strictly larger than 2. Raising the compulsory 3 to exponent 4 likewise gives a contradiction independently of Euler location, hence `v₃(N)=2`. The fixed output already supplies one 3, so no single remaining row can supply two more. The stronger replay filters only rows violating these necessary tests. In particular it does not use this ordinary-column filter as an unsupported exclusion of an anonymous linear Euler window; such windows may be over-retained.

| `x` | named Euler / anonymous nonlinear floor | internal block/allocation pairs | exterior allocations after exact short scan | digits in largest multiplier before finite scan |
|---:|---:|---:|---:|---:|
| [4, ordinary comparison](Anchor22X4Receipt.json) | 2479 | 65→59 | 239→180 | 136 |
| [4, local support lemma](Anchor22X4BansReceipt.json) | 2483 | 65→56 | 239→176 | 134 |
| [6](Anchor22X6Receipt.json) | 2489 | 63→55 | 236→174 | 132 |
| [8](Anchor22X8Receipt.json) | 2499 | 59→51 | 233→168 | 125 |
| [10](Anchor22X10Receipt.json) | 2512 | 53→45 | 229→158 | 117 |
| [12](Anchor22X12Receipt.json) | 2520 | 49→41 | 225→150 | 110 |

Rows for `x=4` are alternative matched comparisons, not additive counts. The remaining internal pair domains and 110–134-digit exterior multiplier endpoints are explicit obstructions to closing any original tuple by these computations alone. No new original tuple, first fiber or shard closes. For example, run the following from the repository root (optionally add `--windows` to print all exterior intervals):

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/D/Anchor22.py --height 4 --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/D/Anchor22.py --height 4 --baseline-x4 --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/D/Anchor22.py --height 12 --check
```
