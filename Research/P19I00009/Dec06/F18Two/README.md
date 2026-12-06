# f18 / h2 whole-cell exclusion

[Verify](Verify.py) independently reconstructs the 21 canonical leaves, binds the 17 historical h2 records to an exact 78-scope predecessor, and cold-checks the new [forest and ECPP packet](Packet.json). It authenticates every new pivot, recomputes full affordable spectra and strict tails, and requires two independent integer recurrences to produce the same floor above `10^2400` for each strict leaf.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/F18Two/Verify.py --predecessor PATH_TO_COLD_F18_FOREST_OUTPUT
```

`--predecessor` compares all h2 records exactly against the frozen predecessor, without rerunning the parent cold proof. `--full-predecessor` invokes the parent's verifier. The [overlay](Overlay.json) contains `initial_scopes`, `closed_exact_scopes`, `splits`, and `remaining_scopes`. The 78 predecessor scopes are covered by 431 certified exact cuts with 485 new ECPP entries, leaving `remaining_scopes: []` and `closed: true`. The final pivot `1702903` has the full live spectrum `[2,4,…,36]` and first unaffordable height `73`; its last survivor, height `10`, has a strict forest floor with base-10 exponent `2461`. The cold replay with `--predecessor` took 51.27 seconds.

Factor discovery and `*Draft.jsonl` are research work only. They are not used by the offline verifier and are not evidence.
