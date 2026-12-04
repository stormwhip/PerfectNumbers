# Joint ordinary receiver capacities: 10 more exact h1 pairs

[The verifier](H1NearJoint.py) first checks the previous near-threshold receipt and uses only its 30 surviving pairs. For each authenticated mandatory owner up to 100000, all affordable even heights are enumerated after prepaying the parity upgrades of all such owners. Exclude output into proved absent primes. Record the return vector to every fixed base and retain the cheapest upgrade for each identical vector. Combine these columns by exact integer dynamic programming: add returns, multiply disjoint input costs, and reject states exceeding any fixed receiver's remaining capacity or the size budget. Keeping the cheapest cost for an identical accumulated return vector cannot remove a cheaper admissible completion. Contributions from other owners are nonnegative; the test does not require known owners alone to fill the fixed debts.

The [receipt](H1NearJointReceipt.json) has 77 owner columns, 921 exact candidate heights and 111 transitions. Ten pairs have no compatible joint return and are excluded; 20 of these selected pairs remain. The full least-prime cover for `v3=0` decreases **2,526 → 2,516**. The other `v3` cases and original second-cell coverage are unchanged.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1NearJoint.py --check
```
