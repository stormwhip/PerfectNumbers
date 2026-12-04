# Batched support screen over the entire h1/v3=0 complement

The [checker](H1BatchSupport.py) applies the same disjoint ordinary parity and joint receiver-capacity screen to every one of the **2,475** retained pairs. Instead of redoing 283,146 trial divisions at every pair, it builds a binary product tree for all primes up to four million. A subtree is skipped only if its product has gcd 1 with the current integer; positive subtrees retain every dividing prime. After peeling, the verifier independently tests gcd 1 of the residual product against the root product. The parent exact receipts are composed by distinct coordinate set difference, not arithmetic totals alone.

One deterministic 12-integer microbenchmark (3,600-bit sample, identical support returned) took 0.548 s with the prebuilt tree vs. 2.720 s with direct trial division, excluding 1.686 s one-time tree construction. This only measures the factor support primitive, not total verification. Another 99 deterministic fixtures compared the two support algorithms directly.

The [complete scoped receipt](H1BatchSupportReceipt.json) excludes **23** further pairs (22 joint capacity, one parity size); **2,452** remain. It executes 2,475 support queries, 1,290,402 affordable owner-height checks, and 44,318 receiver-vector transitions. These exclusions are only for `(18,1), v3=0`; no original second cell closes. Every remaining pair, including its revised lower size floor, is available for another proof.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1BatchSupport.py --full --check
```
