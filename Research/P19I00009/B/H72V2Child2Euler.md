# Final h72 secondary height two: four exterior Euler coordinates excluded

[The checker](H72V2Child2Euler.py) rebuilds the union of the two compulsory-carrier Euler coordinate sets from the authenticated exact secondary-two state. For each coordinate, compute the integer upper bound on `q` using both the prepaid mass and normalized price. With `q=2Mm−1`, scan all positive odd multipliers only when the resulting interval has at most 10,000 entries. Discard inexact returns and base-two Fermat failures; a pass remains unresolved.

The nine short coordinate windows lead to 1,708 multiplier trials and exclude exactly `(0,41,0),(2,26,0),(3,16,1),(5,1,1)`. They are shared by both carriers, so their coordinate projections contract from 631/496 to **627/492**. Long windows and all passing coordinates remain open. The union is not a count of complete return shapes or candidate integers.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child2Euler.py
```
