# `(31,268)` origin: exclude Euler exponent 13

At length 14, neither target can receive Euler supply at the origin: the multiplicative order at either target can only be 1 or 2, and order 2 is excluded by the origin condition. The independently verified [1/8 rough-block reserve](Reserve8Proof.md) first excludes an internal Euler base, then gives a strict exterior cutoff at `q=2067009`. The frozen [near-Euler ordinary premium](../DualKeyBreakthrough2400/Literature/Report.md) is uniform for `q≥200197`; it exceeds `10^18`, with the Euler abundance supplied for free and the actual Euler row not charged as an ordinary row. At `q=200197` this already closes the whole tail. The tax is used only for this cutoff, not multiplied by the explicit ordinary prices within it.

The [verifier](VerifyOrigin13Layer.py) reconstructs all 4,935 remaining candidate bases, including the 44 pinned small bases, and checks the [ledger of exact certified outputs](Origin13Factors.json). Eight small bases use complete recursive plain-price partitions. In the tight `q=5` tree, each live exponent below a node’s owner-only tail has a separately proved, disjoint forced child price, and banned exponents are tested by the exact geometric sum. The unit of coverage is the complete origin exponent layer; neither axis nor the linear grid is affected. After the [21 and 17 layers](Origin21And17Proof.md), this yields `α≤9` within the origin.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin13Layer.py
```
