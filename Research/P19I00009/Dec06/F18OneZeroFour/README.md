# Two exact no-three leaves at `v5=4`

The [cold overlay](Overlay.json) closes only `[18,1,3,0,5,4,71,2]` and `[18,1,3,0,5,4,71,4]`; the parent `v5=4` scope labels the projection, not the closure. The bound replay against the tree 20 cold receipt certified 223 terminal exclusions (133 and 90, respectively), used 425 local ECPP certificates, left no descendant, and took 84.12 seconds.

| `v71` | First compulsory prime | Live exponents | First unaffordable | Terminal exclusions |
|---:|---:|---:|---:|---:|
| 2 | 5113 | 43 | 262 | 133 |
| 4 | 2221 | 46 | 288 | 90 |

Below `71^2,5113^10,3016442826067111579027810742400547^6`, the compulsory prime `421` has 33 live exponents with tail 202. Heights `6` and `28` required two further exact spectra, respectively of widths 5 and 2; all seven leaves have strict lower bounds above `10^2400`.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/F18OneZeroFour/Verify.py --predecessor PATH_TO_COLD_TREE_20_RECEIPT
```

The [checker](Verify.py) consumes the [offline proof packet](Packet.json) and historical inputs, not the discovery logs or factor hints.
