# `(19,30):f2.h10` — five certified children, 11 remaining

From the exact second cell, `89`, `467187333647`, and `2397555791695021` each divide the forced sigma row exactly once. They were suggested by [FactorDB](https://factordb.com/index.php?id=1100000000441436681); the [cold verifier](Check.py) proves exact divisibility and deterministic 64-bit primality without the service. The exact valuation domain on `467187333647` is the even values 2–32; strict raw tail starts at 68. The branch at valuation 32 is excluded by a five-root forest, with both independent recurrences giving the same integer strictly above `10^2400` (decimal-log floor 2404). Stock V22 independently closes valuations 24, 28 and 30 with 385, 293 and 783 terminal leaves. Valuation 26 also cold-verifies (15,513 leaves). Four formerly open exact states were each eliminated with a single native price/size certificate after verifying the small disjoint coprime block factors. This includes three states at the stock depth cap; replacing `open` with a terminal does not increase depth. The other 11 values remain open and neither a second cell nor a first fiber is credited.

A separate bounded 14,000-node producer run had 2,073 open leaves; these are not counted as formal exclusions. Factoring the output remainders at valuations 28 and 30 using [public hints 28](https://factordb.com/index.php?id=1100000015346400518) and [30](https://factordb.com/index.php?id=1100000015346389275) exposed no new factors; no primality assumption follows.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H10/Check.py
```
