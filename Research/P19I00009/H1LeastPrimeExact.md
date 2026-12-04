# Exact least-extra-prime exponent split at v3=190 and 192

[The verifier](H1LeastPrimeExact.py) reconstructs the 23 and seven remaining least-extra-prime labels at the two highest still-live positive 3-adic heights. At each label `q`, enumerate every even exponent affordable under the prepaid original output and fixed input; `q` is disjoint from that original demand. On each new exact state recompute all fixed outputs, reject a forced lesser unnamed prime or an already absent prime, require the minimum abundancy and parity size bounds, and apply the fractional 3-adic return test with the new fixed exponent and complete small-prime support. The previously compulsory owners below `q` remain priced, rather than excluded by the least-extra hypothesis.

The [receipt](H1LeastPrimeExactReceipt.json) covers **5,928** exact exponents. At `v3=190` it excludes 10 of 23 prime labels, retaining 13 labels and 18 exact `(q,vq)` pairs. At `v3=192` it excludes three of seven, retaining exactly `(59,2),(71,2),(73,2),(97,2)`. Neither whole height closes, no other height is tested, and the 65,740 prior bounded labels fall to **65,727**.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1LeastPrimeExact.py --check
```
