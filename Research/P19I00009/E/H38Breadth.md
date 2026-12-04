# h38 bounded breadth reduction

This packet starts from the exact [539-open h38 graft](H38Sizes.md) (normalized SHA-256 `ab7ef1c06fdcb4b88df347445cc50193843ae6fff0df50662fe46616cf674649`), not an alternative root tree. The root is `(19^30,T^12,130027^38)` with the same five independently proved bans. B reserved h38 for this pass and ran h70 separately.

| Verified result | Closed stock terminals | Open stock terminals |
|---|---:|---:|
| Prior h38 graft | 26,966 | 539 |
| This breadth graft | 27,800 | 25 |

The batch discharges **514 distinct previously open prefixes**: 480 direct terminals (298 `conflict`, 177 `size`, five `minover`) and 34 whole prefixes closed by complete one-owner splits. Each of the 298 direct conflicts is an exact state reconstructed by full stock replay from the pinned root (including inherited exact, present and banned labels). The old `open` record makes no arithmetic assertion: [the stock producer](../../../Sources/Cpp/ProofTreeV22.cpp#L488-L496) can emit it on expiry before `analyze`, and the verifier permits it without testing conflict. This is a possible mechanism, not a reconstructed per-row timing cause. Replacing `open` with `conflict` requires stock verification from that exact seed and again in full-tree context; it rederives the exact sigma product and checks the 2-adic, exact receiving-capacity, and inherited absence/presence conflicts. No new mandatory-carry assumption or general obstruction is asserted. The 834 new terminal statements are **not** 834 former open prefixes: they consist of 491 conflicts, 307 size checks and 36 minimum-abundancy checks after splitting. The h38 cell, f12 fiber and shard remain **OPEN**. The cold-replayed graft has SHA-256 `1569cbb9d8b5a3edacbc1db3749c47a2b85fafd1b93761d9178fba1ce3149e73`. The [exported exact 25-state complement](H38Open25.json.gz) has decompressed SHA-256 `9d35f15cac0376c131a461baeed64d58eba7eb08b5ee85e5f63eadc90fe6cd0d`.

The single bounded analytic scan used cached certified factor labels and the trial primes through 75,000. For branches not decided by direct conflict, minimum abundance or strict size after odd top-up, it tried at most six forced-owner choices with ≤18 exact children per choice (1,325 child tests total). It accepted only full splits with every admissible exponent independently closed; no partial split was included. No native root search or h78-specific CRT proof was rerun. The pinned [certificate packet](H38Breadth.json.gz) uses one additional ECPP chain and has decompressed SHA-256 `3d0afe19502ed07eefedfdb62d4c45ed6d85d6b7d92b065b220bd14d8cbdc612`.

```text
python -I -S -B Research/P19I00009/E/H38Breadth.py
python -I -S -B Research/P19I00009/E/H38Breadth.py --frontier .v22-local/H38Open25.json
```

[The checker](H38Breadth.py) rebuilds the pinned parent from B's committed checkpoint, identifies each referenced open state, reconstructs each exhaustive owner-height split, and independently replays the entire graft. No C++ executable, historic discovery cache or network is needed. In the separate E checkout pass `--b-dir ../p19-b-f12/Research/P19I00009/B`.
