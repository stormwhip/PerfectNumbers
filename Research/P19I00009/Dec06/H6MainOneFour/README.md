# f12/h6 primary-one, secondary-four replay

The package handles the 27 exact leaves of the Dec06 frontier whose prefix is `[12,6,854308671269,1,28476955709,4]`. It reuses the historical stage-three forests and spectra after independently verifying them, then checks the new forests and the arithmetic abundance cuts. The proof packet contains 1,034 strict forest terminals, four arithmetic terminals, 54 exact mandatory-prime partitions, and 685 ECPP chains.

Run the [binder entry point](Replay.py) without arguments:

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/H6MainOneFour/Replay.py
```

`initial` contains the exact input scopes selected from the [Dec06 frontier](../Frontier.json), and `remaining` is their exact complement after the [proof packet](Packet.json). Cold replay returned all 27 original scopes and no remainder. The replay uses the committed [plane certificate bank](../F12/PlaneForest.json) and does not consume discovery drafts, logs, or factor hints. No other h6 subtree is covered by this package.
