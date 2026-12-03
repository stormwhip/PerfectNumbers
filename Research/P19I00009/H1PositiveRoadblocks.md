# Least-additional-prime bounds for positive h1 heights

[The verifier](H1PositiveRoadblocks.py) splits the 45 verified positive heights. It prices the ordinary square or higher valuation of every required prime through four million, and upper-bounds each such prime's abundance contribution by `p/(p−1)`. All larger required factors remain among the unknown primes; their mass is not prepaid. For any hypothesized minimum unknown prime `L`, the ascending sequence of eligible distinct primes minimizes the size of their required squares and simultaneously maximizes their abundance. Stop at the first unaffordable square. If even the resulting abundance bound is strictly below 2, some additional prime must be smaller than `L`.

The [receipt](H1PositiveRoadblocksReceipt.json) gives exact strict bounds on 38 heights, ranging from 16,931 to 26,881. For each row the fields are `[v3, L, number_of_eligible_labels_below_L, max_unknown_count_at_L, first_unaffordable_prime, named_count]`. The other seven heights are unchanged. This gives **81,403** finite least-prime labels over 38 heights, not complete `(prime, exponent)` branches or candidate integers, and has not excluded any whole height. A direct single-label tree is large; prefer filtering labels by return congruences or a joint abundance/return budget before a full tree search.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1PositiveRoadblocks.py --check
```
