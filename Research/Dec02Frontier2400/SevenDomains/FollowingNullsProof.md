# Optional follow-up: 41 more exact exclusions, no additional whole parent

These proofs are disjoint from the cold-verified [317-cell union](ReplayAll.py) and from the 106 old-explicit obligations. They only close listed first exponents of still-open parents from the 22 newly expanded nulls.

| Parent | Strict cells in this follow-up | Remaining first exponents |
|---|---|---|
| `42,2,22` | `14,16,18,20,24,32,34,38,48,50,52,56,58,60,66` | `2,4,6,10,12,22,28,30,36,40,42,46` |
| `42,2,26` | `60,76,90,118,120` | `6,10,12,16,18,22,30,36,40,42,46,48,52,58,66,70,72,78,82,88,96,100,102,106,108,112,126,130` |
| `42,2,38` | `18,22,30,33,37,48,57,60,61,66,70,72,73,78,81,82,85,88,90,93,96` | `1,6,12,16,25,28,36,40,42,46,52,58` |

[SupportFollowingNulls](SupportFollowingNulls.json.gz) closes 39 exact exponents by compulsory/optional prime support rerooting and integer forests. Its SHA-256 is `9b33dba18705a21d138fc4d1b34ee6d6e81df620b9fcfd765d1e79a4a4e34d0f`. [Nested22IsolatedExact](Nested22IsolatedExact.json.gz) closes only `42,2,22|16` and `|18`: the former exhausts three post-arithmetic candidates (two strict forests and one exact abundancy leaf) after a strict size tail at 21; the latter exhausts two post-arithmetic candidates by strict forests after a strict size tail at 10. SHA-256 is `75ec09df8ecbe5fcded44bb10170d4def380f8372c5ba1323616843904e5ac83`.

Both packets passed cold isolated verification. The default [aggregate replay](ReplayAll.py) verifies disjointness against every earlier receipt. The resulting arithmetic ledger is **358 excluded / 711 remaining (650 ordinary,61 Euler)** and still **four** completed former-null parents. See the [exact residual table](ResidualAfterOptional358.json). These proofs are kept as a distinct increment over the 317 scope; no old certificate or incomplete child split is credited.
