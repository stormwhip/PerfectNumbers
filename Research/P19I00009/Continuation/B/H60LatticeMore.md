# h60 P2: two more exact tertiary lattice cuts

The [next tertiary packet](Tertiary60Next.py) closes four fixed-Euler odd tertiary heights for Q4 and four even heights for Q2. Its [cold receipt](Tertiary60NextReceipt.json) leaves Q2 tertiary `{2,4,6,8,10}` and Q4 tertiary `{2,4}`; Q8 was independently excluded by the [previous lattice closure](H60Lattice.md).

The [new checker](H60LatticeMore.py) reproduces exterior carrier data for both Q2/R10 and Q4/R4. The former uses the prepaid four-receiver pricing and deterministic composite rejection from [TightBank.py](TightBank.py) and [PrimeFilter.py](PrimeFilter.py); the latter uses three receivers `(T,S,P)`. The unnamed free exterior, named exterior, and interior windows are empty. Only the compulsory `Φ13(T)` carrier remains in either case. The exact enclosure is replayed on the entire carrier and on its disjoint singleton coordinates. Singleton outputs must not be truncated, and their combined count and initial 20 records must match the full result.

| Bounded scope | Exact residual carrier windows | Certified larger-factor bands | Integer roots | Coefficients | Cold receipt |
|---|---:|---:|---:|---|---|
| Q2, R10 | 71 | 2284 | 0 | [Q2 fixture](H60LatticeMore2.json) | [Q2 receipt](H60LatticeMore2Receipt.json) |
| Q4, R4 | 26 | 832 | 0 | [Q4 fixture](H60LatticeMore4.json) | [Q4 receipt](H60LatticeMore4Receipt.json) |

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Tertiary60Next.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/H60LatticeMore.py 2 --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/H60LatticeMore.py 4 --check
```

Remaining h60 states all have primary height 2. Q2 has tertiary heights `{2,4,6,8}`; Q4 has only tertiary height `2`. No additional secondary height or whole second cell is excluded by this packet.
