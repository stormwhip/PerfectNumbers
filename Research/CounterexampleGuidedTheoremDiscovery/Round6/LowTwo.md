# Round 6: targeted `(7,24):f=2` prefix arithmetic and bounded dual forests

**Scope:** odd perfect `N ≤ 10^2400`, `19 ∤ N`, `7^24 ∥ N`, and `Q^2 ∥ N` for `Q=31280679788951`. This is a deliberately **targeted** experiment, not an end-to-end clean autonomous key run. Neither this first exponent nor the key is fully closed. No shard claim.

## Arithmetic rule (no factor bank)

The reusable `derive(rows, inherited)` rule in [LowTwo.py](LowTwo.py) computes the product of odd parts of the fixed sigma values. For each tested small prime absent from the exact rows, a positive valuation in that product is a lower bound for its valuation in `N`, by multiplicativity and `σ(N)=2N`. Raise that minimum only as allowed by Euler parity: it must be even if the Euler prime is fixed elsewhere or if the prime is `3 mod 4`; otherwise the first allowed exponent is even or `1 mod 4`. For an unforced candidate `p`, assume `p | N` and add its smallest admissible positive exponent. Strictly exceeding 2 in the product of these minimum abundancies proves `p ∤ N`; without the hypothesis it proves a local contradiction. Abundancy increases with exponent, so capping selected valuations at 24 only weakens the bound. Every comparison is an exact integer product comparison. The method does not infer any new presence from a heuristic factor hint.

Among the 26 Round 4 survivors, the rule recovers `5 ∤ N` at `g=2,5,14,20,32,38` from forced `3`, gives `3 ∤ N` at `g=9` from forced `5`, and additionally gives `11 ∤ N` at `g=5` from forced small-prime support. No `(g, ban)` pairs are supplied to the rule. The arithmetic-only command reads no prior proof artifact.

## Exact domain and bounded searches

The second pivot is `P=4272842480606632570224757`, with `g=v_P(N)`. The original directly compatible domain is

```
1 2 4 5 6 9 10 12 13 14 16 18 20 21 22 24 25 28 29 30 32 33 34 36 37 38 40 41 42 45 46
```

The original first strict bare-tail exponent is `96`. [Round 4](../Round4/LowSeven.py) excluded `29,33,37,41,45`, leaving 26. [Round 5](../Round5/JointLow.md) tested paired input on all 26 without another second-cell closure. [LowTwoSearch.py](LowTwoSearch.py) tries direct candidates by seed floor, then ranks candidate split axes by exact compatible-domain size and prioritizes nested heights `2,4`. The assisted discovery mode uses inherited factor banks, proof donor labels and available earlier trial forests; it is not evidence of bank-free performance.

### No-bank targeted diagnostic

The `--fresh` diagnostic starts from the original exact second domain, with no prior trial, inherited proof labels/edges, ECPP database, or factor bank in discovery. It uses fresh small-prime trial division, bounded factorization and probabilistic hints; the subsequent pack independently generates the necessary ECPP chains. It remains **targeted** because `(7,24):f=2` and the pivot were selected in advance. Cold replay of the [packet](LowTwoFreshPacket.json) and [receipt](LowTwoFreshReceipt.json) closes three newly covered values: `g=32,38,46`, with dual floors `2408,2405,2410` (decimal logarithms rounded down). The 12 ECPP subjects are checked by the cold verifier. SHA-256: `fda1962e1b334afc0d1e35e7a9ef24a105d6db5ccc45fc376edaac645eb0172b`. Residual after Round 4 plus only this diagnostic: `1,2,4,5,6,9,10,12,13,14,16,18,20,21,22,24,25,28,30,34,36,40,42`.

### Assisted trial (search observations before certification)

All 26 direct candidates ran with a nominal seven-second per-candidate budget. Nineteen had a strict discovery bound and all nineteen passed isolated cold dual replay: `g=5,6,9,10,13,14,20,21,22,24,25,30,32,34,36,38,40,42,46`. The seven other direct candidates `g=1,2,4,12,16,18,28` did not, with observed decimal floors `1351,1985,2350,1623,1524,1473,1956`. The bounded refinement tested 22 third cells. Three selected axes had strict discovery hits:

| `g` | Pivot | Strict bare tail | Original directly compatible heights | Strict discovery hits |
|---:|---:|---:|---|---|
| 4 | 489259423056612972961697088812542999618373799304156871 | 41 | 2,4,6,10,12,14,16,18,20 | all nine |
| 12 | 229833658134028065279676182929221177211826375031058023426573 | 31 | 1,2,4,5,6,8,9,10,12,13,14 | 5,8,9,10,12,13 |
| 2 | 105550861275108717040429323001 | 79 | 1,2,4,5,6,8,9,10,12,13,14,16,18,20,21,22,24,25,26,28,29,30,32,33,34,36,37,38 | 2 |

At `g=2`, the derived ban of 5 excludes third heights `4,9,14,24,29,34` independently of forest growth. At `g=16`, the two tested third heights `2,4` did not give strict discovery bounds. The nested compact-and-pack job exceeded this round's time budget and was stopped. **No nested forest hit is counted as a closure.** The final cold-checked [assisted direct packet](LowTwoPacket.json) has 249 ECPP subjects, SHA-256 `623c6d26e543fafdaaaa7335cac73646840e4795f41f9049ffcadf2862a92a66`, and exact residual `1,2,4,12,16,18,28` after the inherited exclusions.

### Reproduction

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round6'
python -I -S -B "$d/LowTwo.py" --local-only
python -I -S -B "$d/LowTwo.py" "$d/LowTwoFreshPacket.json"
# Discovery only; wall-clock bounded, so order-dependent/minimum observed floors can vary.
python -B "$d/LowTwoSearch.py" direct --fresh --seconds 1 --count 31
python -B "$d/LowTwoSearch.py" pack --fresh
python -B "$d/LowTwoSearch.py" direct --seconds 7 --count 26
python -B "$d/LowTwoSearch.py" nested --seconds 7 --count 22 --max-domain 25
python -B "$d/LowTwoSearch.py" pack
```

Cold verification requires only Python standard library and the repository's frozen replay dependencies. Discovery uses SymPy; generating missing ECPP chains uses PARI/GP. All forest labels and split pivots are proof-verified, and both integer forest implementations must agree exactly and exceed `10^2400`; a decimal floor of 2400 alone is not enough.
