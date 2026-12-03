# Least new prime split for `(18,1), v3=0`

The [roadblock proof](H1Roadblock.py) forces some prime below 150 apart from the fixed or already named owners. Choose the **least** such prime `p`: this makes all 31 branches disjoint and every earlier label absent in a later branch. For each `p`, the [checker](H1Support31.py) enumerates even `e` starting at the greater of two and its prepaid demand rounded up to even. `XD·p^(e−v_p(D))` bounds the entire strict size tail, including when `p` already divides the anonymous carrier. It then checks fixed oversupply/other fixed-state contradictions, output into the locally absent primes (including 3), and mandatory ordinary parity.

The exact bound gives 9,071 affordable pairs before the local tests: 4,542 state conflicts, 1,906 contradictions from output into an absent prime, 5 strict parity-size exclusions, and **2,618 open pairs**. All 31 least-prime labels retain some height. This partition is useful for targeted lookup and proofs but is **not** an argument for expanding all 2,618 branches uniformly, and it says nothing about `v3>0`.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1Support31.py --check
```

The [machine-readable receipt](H1Support31Receipt.json) records every remaining pair. No new whole cell is credited.
