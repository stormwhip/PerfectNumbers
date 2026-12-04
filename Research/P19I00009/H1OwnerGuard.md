# Exact ordinary-owner obstruction in h1 with `v3=0`

[This verifier](H1OwnerGuard.py) first rebuilds and compares all 2,618 pairs from the [least-prime cover](H1Support31.md). In a pair it pays the minimum parity top-up of every authenticated compulsory owner up to 1000 and of 4241. When testing a specific owner `r`, it substitutes that owner's true incremental cost `r^(e−v_r(D))` for its booked parity factor, retaining all other booked factors. Since Euler is already fixed, `e` ranges over even heights only. Every allowed height must avoid output into 3 and earlier least-prime labels and fit the exact remaining valuation of each fixed receiving prime. If no affordable height satisfies these conditions, the pair is impossible.

The [exact receipt](H1OwnerGuardReceipt.json) cuts **72** pairs: 10 by combined parity size, 61 because 4241 has no admissible affordable height, and one for owner 599. It retains **2,546** exact pairs. The `--joint` pass simultaneously charges each owner's first compatible incremental cost instead of only parity. These costs belong to different primes, so their product is a further necessary size bound, even if their joint return isn't compatible. It excludes **11** additional pairs and leaves **2,535**, with all 31 least-prime labels represented. The [joint receipt](H1OwnerGuardJointReceipt.json) records each retained size floor for prioritization. This does not affect `v3>0` or close the original `(18,1)` cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1OwnerGuard.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1OwnerGuard.py --joint --check
```
