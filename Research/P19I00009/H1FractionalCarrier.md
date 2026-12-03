# Fractional carrier pricing with cyclotomic parity

[This checker](H1FractionalCarrier.py) replaces the half-mass charge of the [previous bound](H1ReturnCarrier.md) by a rational power `b/k`. For each cutoff `L` it certifies `CAP^(k−b)≥L^k`, so the remaining exponent fraction still pays every required 3-adic return. The rough carrier also includes the right number of distinct ordinary parity premiums from its pairwise coprime nonsquare components. Apply the fraction to the entire tightened carrier, then compare exact kth powers. No parity premium is charged twice.

The [receipt](H1FractionalCarrierReceipt.json) excludes `v3=196` at `L=1999`, `b/k=1/2`. The positive-height complement falls from 45 to **44**. The additional fractions tested do not close more heights on this input; the successful cut uses the added rough parity premiums.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1FractionalCarrier.py --check
```
