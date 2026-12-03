# h38: three more whole prefixes at the exact 25-open frontier

The [25-open parent](H38Open25.json.gz), normalized tree SHA-256 `1569cbb9d8b5a3edacbc1db3749c47a2b85fafd1b93761d9178fba1ce3149e73`, is reconstructed from B's original h38 seed and five independently proved local bans. The exact reconstructed frontier must match the frozen 25 states before the new [certificate](H38Last25.json) is considered. The certificate needs no additional ECPP chains.

One bounded analytic pass evaluated 170 exact states, using cached certified factors, trial primes through 200,000, strict stock `size`/`minover`, arithmetic conflicts, and at most two forced-owner splits. Its shortlist allowed eight first owners and four second owners, at most 18 heights per choice. It made no native producer runs and applied no h78-specific CRT premise.

| Original open row (zero-based) | Distinguishing fixed rows | New checked terminals |
|---:|---|---:|
| 45369 | `1922507159^2,17970716453^22,40043070799^2,854308671269^2` | 40 |
| 45432 | `1922507159^2,40043070799^22,854308671269^2` | 29 |
| 45586 | `1922507159^30` | 26 |

All three also have the original root and the 39-digit `323382274313407144048000796065811867181823^4`; their full exact and ban sets are bound by the replay, not just the distinguishing rows in this table. The tree goes from **27,800 closed / 25 open** to **27,895 closed / 22 open**. The 95 new terminal statements close three prior prefixes, not 95. The h38 second cell and shard remain **OPEN**. Graft SHA-256 `3ef2bb09e8cfdbc8151dbaa1648f7b04a6ff3d739535741ca2870feae5be81aa`; the [exact 22-state export](H38Open22.json.gz) has decompressed SHA-256 `c7fd0561cc88c4af848cd8362129c1da4730a057fdfa666043902ba3417e73f3`.

The 25-state cohort had 218–701 decimal digits of raw size headroom, and trial/cache strict-size floors of 1,767–2,218. Across this discovery pass, each had 12–18 detected mandatory labels, 10–17 of odd incoming multiplicity, and **no fixed Euler row**. The scanned odd labels offered no receiver whose possible odd orders all exceed the corresponding affordable length. These are cohort diagnostics, not proof that the 22 residual states are feasible.

```text
python -I -S -B Research/P19I00009/E/H38Last25.py
python -I -S -B Research/P19I00009/E/H38Last25.py --frontier .v22-local/H38Open22.json
```

[The checker](H38Last25.py) binds the three exact seeds to the rebuilt root, cold-verifies each complete standalone proof, grafts them at the corresponding authenticated `open` records, and cold-replays the full merged tree. It verifies that the ordered list of remaining exact states is precisely the earlier 25 minus these three, with no new open children. In the isolated E checkout add `--b-dir ../p19-b-f12/Research/P19I00009/B`.
