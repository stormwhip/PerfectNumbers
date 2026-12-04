# h72 primary height two, secondary height twelve

The [factor cache](https://factordb.com/index.php?id=1100000001140816382) supplied four factors of `σ(40043070799^12)`. The [checker](H72V2Child12.py) rebuilds the compulsory split, authenticates the two smaller factors deterministically and the two larger factors from [offline ECPP witnesses](Packets/H72V2Child12Primes.json), and checks their complete exact product and unpaid-demand divisibility. The check uses no network or discovery dependency.

The exact three-target pricing then excludes this secondary exponent: named/nonlinear and remaining linear lower bounds have decimal floors **2850** and **2655**. Comparison with `10^2400` is strict in both cases. This is a cut at exponent 12 only, not a closure of primary height two or the h72 cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child12.py --check
```
