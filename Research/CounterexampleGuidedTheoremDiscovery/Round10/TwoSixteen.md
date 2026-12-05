# Assisted exact f2:g16 remaining paths

Scope: `(7,24)`, `N<=10^2400`, `19 ∤ N`, `f=v_31280679788951(N)=2` and `g=v_4272842480606632570224757(N)=16`. Only the residual third heights `{6,10,12}` and fourth path `(h,k)=(4,2)` were explored. This is manually directed assisted computation, not an autonomous CGTD run.

The [initial packet](TwoSixteenPacket.json) and [receipt](TwoSixteenReceipt.json) independently verify `h=12` and `(h,k)=(4,2)`, at exact strict floors 2416 and 2400. It used 261 ECPP chains (23 newly produced) and packed/replayed in 44.75 s. SHA-256 `40725e349535f8f20c321bc340934ac7d1c229d3f7df15f68ba97d469df3ecf6`.

- **`h=6`:** Direct discovery improved 1793→2116→2214 and was abandoned as a direct route. A stronger compulsory factoring tier (108 ECM curves, B1=280000, 65 s Linux timeout) found three prime factors of the 637-bit remainder. The strongest is `5206420098562157561288161`; exact fourth domain `{1,2,4,5,6,9,10,12,13,14,16,18,20,21,22,24}`, tail 50. Fifteen strict forest candidates scored from 2460 to 3576. The independently derived arithmetic contradiction at fourth height 14 uses forced `3²`, `5¹`, `11²`, `71²`; the exact abundancy product is greater than 2 (approximately 2.2545), so no forest is needed at that height.
- **`h=10`:** Initial seed improvement 2026→2310, then targeted witness ECM and a resumed forest reached 2399. Head increases 96→128→160→256 did not increase that floor. A final targeted pass factored only the actual residuals of minimizing witnesses and the graph crossed the strict integer cutoff at floor 2400. No useful fourth pivot was found (width at least 60); the 1081-bit compulsory remainder did not split in the 65 s strong test.
- **`h=12`:** A compulsory prime `35263072910064473449` gives width 13, but the improved direct forest sufficed (strict 2416 in 10.86 s). **`h=4,k=2`:** The compulsory prime `14556848797` was useful as a root rather than a width-36 pivot; the changed forest crossed at floor 2400 after 10.52 s.

The [supplement](TwoSixteenSupplementPacket.json) / [receipt](TwoSixteenSupplementReceipt.json) cold-verify h10 at floor 2400 (strict), plus all 16 h6 fourth values: 15 exact forests (minimum floor 2401) and the one local abundance closure. It used 519 ECPP chains (104 newly generated), total package/cold time 221.29 s, SHA-256 `2e3f73f8e846e8765f963969a03e1a727abe1fb4b8dcc08948d62d077fd55f19`. The [standalone matching-axis cold union](TwoSixteenUnionReceipt.json) checked all five packets in 81.217 s and has **no remaining paths under g16**; it closes this second fibre only, not first fibre f2, the key, or any shard.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round10/TwoSixteenJoin.py
```

[Producer](TwoSixteen.py) uses the frozen LowTwo arithmetic and equal dual integer forest replay. [Strong compulsory axes](TwoSixteenStrongCompulsory.json) and the [h6 split trial](TwoSixteen6Split.json) record discovery data. The proof packets never need these hints at replay.
