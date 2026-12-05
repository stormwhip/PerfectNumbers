# Assisted f18:g6 final scoped nested supplement

This supplement only addresses `h36:k6` and `h6:k16`. It preserves the accepted outer axes and does not replace the [frozen Round11 bounded patch](SixNestedBoundedPacket.json). Replay uses both earlier rounds and the selected [final supplemental packet](SixLastNestedFinalPacket.json) with the independent [scoped verifier](SixLastNestedReplay.py).

- `h6:k16`: a bounded four-family ECM campaign found forced `957950553827` in the 778-bit compulsory residual. Its exact fifth axis has 20 heights, but the additional root and fresh witness factors instead yielded an unmasked direct forest at floor **2425**. No alternative fifth axis is counted.
- `h36:k6`: forced fifth pivot `3171404237` has 34 compatible heights, strict bare tail 102. A four-second screen and focused witness feedback close its children, with rederived abundancy or return cuts where applicable. Fifth `j=6` further splits at forced `5012028993965056577636819507729972934589697186334534329`, exact `{1,2,4,5,6,8}`, strict bare tail 17. Two exact arithmetic children combine with four strict forests; final `l=2` crosses at 2400 (strict). Fifth `j=18` closes at 2401, and final fifth `j=12` closes at 2400 (strict). The latter progressed 2243→2277→2317→2342→2390→2400 under a larger head and actual minimizing-witness feedback. Separate higher-stage [compulsory factoring](SixLastNestedFinalStage.json) completed 69 stage-two passes without a split, and was not used as proof.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round11'
python -I -S -B "$d/SixLastNestedReplay.py" "$d/SixLastNestedFinalPacket.json"
```

The [final LF-byte cold receipt](SixLastNestedFinalReceipt.json) verifies 31 strict forest leaves after independently replaying the inherited scope. The remaining fifth heights `{21,29,33,37,41,45,49}` and the remaining sixth heights `{1,5}` are all closed by the verifier's local arithmetic. This only settles the two scoped exact branches; it takes no credit for the other branches, whole key, or any shard.
