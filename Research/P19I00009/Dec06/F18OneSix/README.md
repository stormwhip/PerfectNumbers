# Exact h1 root `[18,1,3,6,5,6]`

The [cold overlay](Overlay.json) excludes the sole exact initial scope by 54 terminal cuts and 100 local ECPP certificates. Cold replay against tree 16 took 4.97 seconds and returned `closed: true`, `remaining_scopes: []`.

The mandatory owner `4241` has 44 live heights (first unaffordable height 267). At height 4 the debt requires `41`, whose live spectrum is empty (first unaffordable height 583). At height 66 the mandatory owner `4174369` has 11 live heights (first unaffordable height 75); the last survivor, height 6, has a forest lower bound with base-10 exponent 2553. Every forest is checked by two independent exact integer recurrences above `10^2400`.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/F18OneSix/Verify.py --predecessor PATH_TO_COLD_TREE_16_RECEIPT
```

The [checker](Verify.py) consumes only the offline [packet](Packet.json) and the historical inputs. The discovery drafts are not trusted by this replay. No other h6 root is addressed.
