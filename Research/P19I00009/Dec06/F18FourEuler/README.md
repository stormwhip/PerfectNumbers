# Fixed Euler branch `[18,4,13299301,1]`

[Verify.py](Verify.py) cold-checks only the six exact leaves at `23497` heights `2,4,6,10,18,22`, using the offline [packet](Packet.json). The [frozen predecessor](Predecessor.json) is the projection of the h4 forest (10 leaves at this root) minus the four independently verified role cuts at heights 28, 30, 40 and 60. Historical forest cuts, including heights 8, 12 and 16, are not counted again.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/F18FourEuler/Verify.py --predecessor FOREST_RECEIPT ROLE_RECEIPT
```

The optional receipt arguments compare those precise projections against the frozen copy; they do not rerun the historical checkers. The output includes `scope`, `closed`, `initial_scopes`, `closed_exact_scopes`, `remaining_scopes`, and `splits`, as shown in the [cold overlay](Overlay.json). All new compulsory pivots, live spectra and first unaffordable heights are recomputed. Each leaf forest must pass two independent exact lower bounds above `10^2400`; all new large primes are authenticated from offline ECPP entries. Trial outputs and factor searches are not trusted by the verifier. The fixed Euler root is closed: 6 initial scopes, 145 certified exact terminal cuts, 255 new ECPP entries, and no remaining scopes. The paired-receipt cold replay took 43.60 seconds. The last two leaves, at `122084732773788997` heights 6 and 8, have strict lower bounds with base-10 exponents 2406 and 2462. This root closure does not close the whole `[18,4]` cell.
