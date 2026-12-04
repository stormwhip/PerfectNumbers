# Least-extra-prime label exclusions by lower abundance

For each live height with a [finite least-prime cover](H1PositiveRoadblocks.md), [the checker](H1LeastPrimeAbundance.py) reconstructs the candidate labels and the compulsory ordinary powers supported by the complete small-prime sieve. Test each additional prime at its minimum ordinary exponent 2. If multiplying its abundance by that of the already compulsory rows is strictly greater than 2, no higher exponent at this label can work. This tests the entire label without enumerating any exponents.

The [full label receipt](H1LeastPrimeAbundanceReceipt.json) first restricts to the 37 bounded heights still live after the [fractional carrier cut](H1FractionalCarrier.md). It excludes **275** of 79,440 labels, leaving **79,165**. The seven positive heights without a least-prime bound and the entire `v3=0` branch are untouched. No height is removed by the label filter alone.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1LeastPrimeAbundance.py --check
```
