# Three additional whole-parent proofs from the old-explicit ledger

These three parents belong to the explicitly expanded set, not the 22 old `null` markers. Earlier accepted coverage plus [old f42](Old42Proof.md) and [old f58](Old58Proof.md) left [102 live cells](ResidualOld102.json). The three additional parent closures below remove eight more cells. The final total is **94 remaining of the original 106 deduplicated live cells, five newly closed old-explicit parents**. The 1,069-obligation new-domain ledger is separate.

| Parent | Remaining first exponents after prior published receipts | New proof |
|---|---|---|
| `42,10,70` | `2,6` | [Old7010Exact](Old7010Exact.json.gz) |
| `42,10,102` | `1,2,4` | [Old10210Exact](Old10210Exact.json.gz) |
| `42,2,102` | `1,2,4` | [nested h=1](Old1022H1Exact.json.gz), [support h=2,4](Old1022SupportExact.json.gz) |

- `42,10,70`: the forced first pivot `3754733257489862401973357979128773` gives nested obligations at `h=2` (tail 63, 53 finite arithmetic rejects, nine terminal forests), and `h=6` (tail 18, 14 arithmetic rejects, three terminal forests). The last deep case `h=2,k=4` is verified at floor **2783**.
- `42,10,102`: the forced first pivot `6957596529882152968992225251835887181478451547013` gives exhaustible exact nested domains for `h=1,2,4` with strict tails respectively at `39,29,9` and all residual fibers checked. The final previously-open `h=1,k=2` has verified floor **2588**. The first pivot at `h=1` is Euler, so all second cases there are ordinary.
- `42,2,102` has the same first pivot but different exact `173`-valuation. Its `h=1` nested domain has strict tail at `40`, 34 arithmetic rejects, and all five retained second exponents closed; the previous blocker `k=2` has verified floor **2590**. The two other first exponents `h=2,4` are checked by all possible optional support masks and strict forests in their noncontradictory masks.

| Packet | SHA-256 |
|---|---|
| [Old7010Exact](Old7010Exact.json.gz) | `513723da2ade4a936a07e4e548cadb11340881ff6287c117a8e7c48b6d151c97` |
| [Old10210Exact](Old10210Exact.json.gz) | `954d35864cf83565d71b8d21c15fbe8ce7ee13228084f248d78f1bbd32fe49b9` |
| [Old1022H1Exact](Old1022H1Exact.json.gz) | `409def062e5f81081e28e9a378aa9912c10e19083e6b366e411880f81aa9dd6d` |
| [Old1022SupportExact](Old1022SupportExact.json.gz) | `3b25609fce1a829c44b91e31951e97e5b13599768f5c08822bb4e59d9d919acb` |

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyOldLive.py Old42Exact.json.gz Old58Exact.json.gz Old7010Exact.json.gz Old10210Exact.json.gz Old1022H1Exact.json.gz Old1022SupportExact.json.gz
```

[VerifyOldLive.py](VerifyOldLive.py) checks the pinned prior manifests and exact arithmetic, requires every offered top-level cell to close, and rejects overlap before credit. The [residual table](ResidualOld94.json) is derived from precisely these receipts. No key or shard closure is asserted.
