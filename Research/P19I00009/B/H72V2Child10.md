# h72 primary height two, secondary height ten

The [factor cache](https://factordb.com/index.php?id=1100000001058468732) supplied three factors of `σ(40043070799^10)`. [This checker](H72V2Child10.py) shares the [exact product and role pricing routine](H72V2Child12.py), authenticating both small factors deterministically and the large prime via an [offline ECPP witness](Packets/H72V2Child10Primes.json). The entire sigma product and divisibility into unpaid demand are verified locally.

The two lower prices have decimal floors **2853** and **2528**, both strictly above the limit. Together with the verified cuts at 12 and 14 and the separate high-exponent cuts, the secondary complement is now `{2,4,6,8}`. The exponent-eight role diagnostic does not remove that height.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child10.py --check
```
