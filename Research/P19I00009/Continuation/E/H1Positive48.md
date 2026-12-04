# h1, v3=48: complete five-output factorizations on the remaining children

The [first two-target receipt](H1Positive4852Receipt.json) starts from all 167 live mandatory-five children at `v3=48`, closes 153, and keeps `v5=6,10,12,16,22,30,36,40,42,46,48,52,58,60`. The [refinement](H1Positive48.py) authenticates the entire `σ(5^e)` factorization for each of these 14 children. Factors below `2^64` use the stock deterministic prime registry. For larger ones the base-two Pocklington checks in the [shared price module](H1Positive66.py) verify all supporting factors and the product bound explicitly. Discovery hints do not enter verification.

The price includes all ordinary owners from these completely factored blocks, with exact return-capacity vectors and disjoint anonymous parity bounds. This does not claim knowledge of `Φ19(T)/(19·42409)`. In the [refinement receipt](H1Positive48Receipt.json), ten additional children are eliminated by the strict size bound. The four exact residual heights are **`6,10,12,16`**, with floors `2361,2390,2374,2377` respectively. No whole h48 layer is attributed.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1Positive48.py --cold-parent --check
```
