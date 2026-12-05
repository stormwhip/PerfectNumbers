# Round 10: assisted canonical `(7,24)`

Four further second fibres have complete cold certificates: [f2:g16](TwoSixteen.md), [f2:g28](TwoTwentyEight.md), [f18:g10](EighteenTen.md), and [f18:g12](EighteenTwelve.md). These are assisted, not autonomous. The complete first-fibre count remains **41/43**. The only remaining second values are f2:g1, f2:g18, and f18:g6. The exact fixed-Euler [g1 split](TwoEuler.md) and [additional two forest leaves](TwoEulerMid.md) are still partial. The [g6 return-price cutoff](EighteenSix.md) is partial too. No key or shard is published as closed and the formal ledger is unchanged.

The [cold composer](AssistedTen.py) runs the inherited exact full-domain replay and each admitted packet verifier in isolated Python processes. It does not load any discovery factor source or trust a persisted closure receipt. It fails `--require-key` while any original first height survives.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round10/AssistedTen.py --workers 6
```

Two alternatives produced narrower open subdomains, not whole keys: [canonical `(13,4)`](Alternative.md) and [canonical `(19,30)`](NineteenThirtyReturn.md). The autonomous total remains independently frozen at 25/43 for `(7,24)` and consumes none of these assisted files.
