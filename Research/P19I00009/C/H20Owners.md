# f18.h20: complete secondary factorization and partial Euler exclusion

Starting from [D's verified cyclotomic split](../D/F18H20Factors.py), one capped local ECM run (18 curves, B1=75,000, timeout 65 seconds) split the remaining factor as `35989637117689062617083 × 2233708923792387433596542527687`. The [cold checker](H20Owners.py) authenticates both with bundled offline ECPP chains, replays D's earlier factors, and checks the exact product `σ(42409^20)`. Discovery tools are not needed for replay.

The exact owner ledger gives lower-bound floors 2475 for named or nonlinear Euler and 2460 for a named exterior emitter. Both are above 2400 and are excluded. The unnamed interior and unnamed exterior alternatives (floors 2148 and 2119) remain; the original cell is **open**. No broad scan was started.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/H20Owners.py --check
```

[Exact receipt](H20OwnersReceipt.json).
