# Exact exponent refinement of the 18 least-prime labels at height 180

[The verifier](H1Finish180.py) binds the 18 still-live labels from the [variable-height screen](H1Top180.md). It first applies the [exact least-prime split](H1LeastPrimeExact.md) just to those labels, checking every affordable even exponent. Then each surviving pair receives the [coupled fixed-receiver and 3-adic return test](H1Top192.md). The restricted splitter does not mark an entire height closed when it checks only a subset of the unreduced original labels.

The [exact receipt](H1Finish180Receipt.json) checks **3,678** exact exponents. The first pass retains 91 pairs; the coupled test reduces these to **22** exact pairs on **13** prime labels. It excludes the five labels `103,109,113,137,139` completely. Height 180 remains open, and the global bounded-label complement falls from 65,051 to **65,046**, with no change at other heights.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1Finish180.py --check
```
