# Return-cost filtering with a fixed least-extra-prime label

[The verifier](H1LeastPrimeReturns.py) uses the exact least-prime limits from the [roadblock proof](H1PositiveRoadblocks.md) and excludes the labels already covered by [minimum abundance](H1LeastPrimeAbundance.md). For a given least additional prime `q`, an unpriced ordinary base smaller than `q` does not occur. The global 3-adic return bound can therefore omit its discount. Accumulate the allowable discounts as a suffix product in decreasing prime order. Price `q` separately at its mandatory square with the exact prepaid-exponent ratio. Named owners remain explicitly priced even below `q`; rough carrier bases lie outside the label range and obey the [fractional carrier inequality](H1FractionalCarrier.md). The integer root is checked to be a floor, so rounding cannot create an exclusion.

The [receipt](H1LeastPrimeReturnsReceipt.json) excludes **13,425** of **79,165** labels on the 37 bounded positive heights, leaving **65,740**. Cuts occur at eight exact heights; no height is fully closed. This remains a least-prime-label result, not a statement about all `(18,1)` possibilities.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1LeastPrimeReturns.py --check
```
