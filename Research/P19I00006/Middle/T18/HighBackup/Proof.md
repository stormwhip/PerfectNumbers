# Exact nested escape for `f=22, e=4, h=2`

In addition to the exact `(19,18), t=18` prefix, fix `v_682621057=22`, `v_28843=4`, and `v_1725966669365401=2`. The fixed odd sigma quotient forces the deterministically verified prime `Z=76544487960776461`. Recomputing parity, abundancy, fixed valuation oversupply, and the exact lcm size bound gives the live exponents

`1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32`.

The raw tail begins at `66`. [ReplayHighBackup.py](ReplayHighBackup.py) verifies each packed exponent using independent fixed/optional Euler forest recurrences, exact arithmetic, and offline primality. The [cold receipt](Receipt.jsonl) records exit-success coverage of all 24 cases. The verifier reports `complete_h2=true` only when every live exponent is excluded. Neither the rest of `v_28843=4` nor any other `f=22` scope is considered covered by this packet alone.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/HighBackup/ReplayHighBackup.py
```
