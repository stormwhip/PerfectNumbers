# h1: exact selected v3=16, v5=10 towers

The [offline checker](Verify.py) binds the two selected `12207031` heights 4 and 12 to their exact three-scope remainder from the cold tree-15 receipt. It independently checks divisibility, roles, the inherited five conditional absences, the ECPP subjects, and dual exact lower bounds above `10^2400`. The three terminal bounds have base-10 exponents 2528, 2512 and 2882. The [overlay](Overlay.json) is closed and leaves no exact residual in the selected towers; it does not claim anything for the same heights under `v3=6` or `v3=12`.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/F18OneSixteen/Verify.py --predecessor PATH_TO_COLD_TREE_15_RECEIPT
```
