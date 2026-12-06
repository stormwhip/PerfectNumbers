# h1 exact v3=16 roots at v5=6 and 42

The [cold overlay](Overlay.json) excludes both roots: 2 predecessor scopes, 24 exact terminal cuts, 41 local ECPP certificates and no remaining scopes. The paired cold replay against the tree-15 receipt took 1.68 seconds. The height-42 root uses a direct forest (base-10 exponent 2409). The height-6 root splits on compulsory prime `34511`: all 23 affordable heights are closed, and `212` is the first unaffordable height.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/F18OneSixteen/FortyTwo/Verify.py --predecessor PATH_TO_COLD_TREE_15_RECEIPT
```

The [checker](Verify.py) validates each forest with two exact integer recurrences and compares any duplicate inherited ECPP chain for exact equality. No assertion is made for other h1 roots.
