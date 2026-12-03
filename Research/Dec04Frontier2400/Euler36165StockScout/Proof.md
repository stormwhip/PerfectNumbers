# Eight exact α165 stock scout cases

This limited stock scout uses the exact [census lists](../Euler36165Scout/Census.json), pinned by SHA-256, and does not rerun them. The two exact q5 cases have [separate independent proofs](../Euler36165Scout/Q5Receipt.json); they are not counted as stock. No cap change is asserted here.

The [strict scope](Replay.py) fixes four height/base pairs per height. At h102, q=29,397,1321 were donor-enriched and q=4657 was searched bare. At h108, q=73,397,1321 were donor-enriched and q=3637 was searched bare. The two bare cases are the maximum residual base at their respective heights. All eight cases passed the [cold stock receipt](ScoutReceipt.json), each with one terminal: four `joint-cyclo`, two `price`, and two `size`. The accept-and-replay pass took 80.896 seconds. Donor data and producer output do not count; only successful replay of published certificates does.

The remaining 158 stock coordinates are not implied by sampling. A possible broader run would start by trying cheap bare probes at larger bases, enrich only necessary gaps, and retain sequential exact proof acceptance to avoid contention; it would use a new full-layer scope and not mutate this scout.
