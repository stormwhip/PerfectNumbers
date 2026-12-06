# Exact h1 root `[18,1,3,12,5,6]`

The [cold tree-16 overlay](Overlay.json) binds the exact five-scope predecessor at `797161` heights 2, 16, 22, 36 and 70. All are excluded. The authenticated replay used 11 local ECPP entries and took 11.31 seconds.

- Height 2: the exact debt requires `61`. Its affordable live spectrum is empty and its first unaffordable height is 528.
- Heights 16, 22, 36 and 70: strict forest lower bounds have base-10 exponents 2455, 2431, 2420 and 4331. The last uses the offline ECPP certificate of a 408-digit divisor of `sigma(797161,70)`.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/F18OneTwelve/Verify.py --predecessor PATH_TO_COLD_TREE_16_RECEIPT
```

The [verifier](Verify.py) authenticates the inherited conditional absences, mandatory pivot, full live spectrum, and two independent exact forest lower bounds. The [packet](Packet.json) is independent of the discovery scripts and their factorizations. Nothing here applies to another h12 root or to h6.
