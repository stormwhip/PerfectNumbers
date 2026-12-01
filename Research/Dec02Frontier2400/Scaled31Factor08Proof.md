# `(31,268)`: strict cutoff `q<8·10^581`

Starting from the [one-unit result](Scaled31Factor1Proof.md), the [new receipt](Scaled31Factor08Coverage.json) exhausts all 26 windows at the smaller exact threshold. The two analytic cyclotomic cases permit 1,092 and 17 multipliers, with minimum strict decimal floors 2413 and 2415, respectively. The largest CRT window has 59,893,361,233 candidates meeting the primary congruences and zero meeting the additional necessary congruences.

For the analytic cases, allowed cyclotomic multipliers are generated exactly in increasing order from primality by Eratosthenes and the congruence restriction on their prime factors. Prime factors in the ordinary family are `1 mod 2d`, so a nonprime allowed product has an allowed proper quotient and a prime factor in that progression at most its square root. An exceptional factor `d` where permitted is adjoined only once. Each allowed multiplier then receives its own exact Hensel caps.

The [cached CRT join](FastJoinFirst31.cpp) computes each sorted right-class residue modulo the first additional small modulus once. For each left residue and wrap, a single shift turns that cache into the first divisibility test. This is the same exact test as in the [original join](FastJoin31.cpp); 1,200 generated wrapped windows produced byte-identical outputs. All additional tests and the final divisibility check remain unchanged.

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PNKernelRough
c++ -O3 -std=c++17 FastJoinFirst31.cpp -o /tmp/PNFastJoinFirst31
python -I -S -B VerifyScaled31.py 8 /tmp/PNKernelRough /tmp/PNScale08.json --exponent 581 --fast-join /tmp/PNFastJoinFirst31 --workers 3
```

This strengthens the conditional Euler-prime bound. It does not close the origin, either axis, the whole key, or a shard.
