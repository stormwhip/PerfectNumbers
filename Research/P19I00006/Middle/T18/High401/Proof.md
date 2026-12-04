# Exact 401-root completion of the remaining high-fiber leaves

Scope is `t=18`, `v_682621057=22`, `v_28843=4`, `v_1725966669365401=1`, and `k=v_27075685837` equal to 16 or 28. The odd-prime Euler component is already fixed by the fourth row after the canonical root; every other prime has even exponent. The frozen parent forest in each scope certifies `401` as a root, i.e. it divides the fixed odd sigma product and is not part of the exact prefix.

[Replay.py](Replay.py) authenticates those parent forests and computes exact per-exponent prices at the named root. Holding `j=v_401` fixed activates precisely the designated root's children that divide `σ(401^j)`, priced with the appropriate output valuation. Every other root uses the ordinary minimum. The prefix's anonymous mass and the named roots are charged only once. A second recurrence reconstructs the support stripping, valuations, exact activation, and uncapped ordinary subtree minima with integer arithmetic. Enumeration starts at the first even exponent meeting the fixed supplier valuation, and stops at the first bare monotone product over `10^2400`. Banned-prime exits are valid only because the exact abundance floor was independently checked.

The two screens leave `j={2,4,6,8,10,12,16,22,40,96,100,102}` for `k=16`, and `j={2,4,6,10,12,22,96}` for `k=28`. Each residual cell is replayed with 401 moved into the exact prefix. This exposes all of its fixed odd sigma output to the availability and valuation calculations (including the extra 971 cost at `j=96`); the forest does not assume complete factorization. An exactly saturated prefix prime only forbids additional sigma output, not its presence. Both full-cell prices must be strictly above `10^2400`.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/High401/Replay.py 16
python -I -S -B -X int_max_str_digits=0 Research/P19I00006/Middle/T18/High401/Replay.py 28
```
