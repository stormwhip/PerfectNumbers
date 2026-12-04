# Sharper rough parity via cyclotomic factors

The previous support screen treats each fixed prime-power sigma output as one block. [This verifier](H1CycloRough.py) replaces those outputs with their exact cyclotomic factors, peels fixed and already priced owners, then merges blocks which share a factor. It checks the resulting product and pairwise coprimality. Thus a prime counted by one rough block cannot pay for another or for a known owner. Every remaining nonsquare block charges at least one ordinary parity premium above four million. The premiums are reserved before computing the joint receiver capacity.

The [exact receipt](H1CycloRoughReceipt.json) tests all 129 retained `(18,1), v3=0` pairs with prior floor at least 2350. It excludes **16** (three by parity mass and 13 by joint capacity), including `(7,564)`, which the preceding screen left with floor 2399. One tested state has five disjoint nonsquare blocks after peeling. These are scoped exclusions: 113 of the selected pairs and **2,413** pairs in the full `v3=0` complement remain.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1CycloRough.py --check
```
