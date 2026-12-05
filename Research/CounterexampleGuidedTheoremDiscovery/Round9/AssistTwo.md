# Assisted `(7,24): f=2` follow-up

This is targeted assisted research under the same exact prefix and `N ≤ 10^2400` limit as [Round 6](../Round6/LowTwo.md), not a clean autonomous run. No first, key, or shard closure is claimed. The inherited second pivot is `4272842480606632570224757`, the original second domain is the same 31 values in the Round 6 report, and the strict bare second tail is `96`.

## Newly certified second value

**`g=4` is closed.** The third pivot is `489259423056612972961697088812542999618373799304156871`, the exact third domain is `[2,4,6,10,12,14,16,18,20]`, and the strict bare third tail is `41`. Both exact integer forest implementations agreed and exceeded the bound at every third exponent. Decimal floors in domain order: `2429,3732,2401,2869,2856,5739,3384,3480,4524`. The two scoped masks `3 ∤ N` at heights `4,14` follow from forced `5` in those exact prefixes.

The [standard packet](AssistTwoStandard.json) has 288 prime-certificate subjects (one is the outer pivot) and its [standard receipt](AssistTwoStandardReceipt.json) has nine strict paths. Packet SHA-256: `b532001fe48a40e4b4ae4f9935bdbb4396d55cadc9b330f058c9d32f0eec7c99`. The [LowTwo-format packet](AssistTwoPacket.json) and [receipt](AssistTwoReceipt.json) independently give the same coverage under [Round 6's replay](../Round6/LowTwo.py); packet SHA-256: `872e59f639ede8a8d700f334871d561c31b0f526924a990c890d53bde6a66f52`. The two packet formats certify the same result and should **not** be counted as separate contributions.

Together with prior Round 4 and Round 6 exclusions, the exact remaining seconds are **`[1,2,12,16,18,28]`**. The first bounded direct rerun on all six did not find another strict bound; observed decimal floors were `1509,2066,1710,1573,1524,2033`, respectively. A second 22-second pass raised those floors to `1580,2120,1785,1663,1679,2092`, again with no new whole second closure. The bounded ECM pass found witness-row factors, but no factor of the still-unresolved compulsory output cofactor at any of `g=12,16,18,28`. At `g=12` the later 25-second searches of `h=1,2,4,6` improved their decimal floors to `1902,2081,2001,2196`, still below the target.

The extended [packet](AssistTwoResidualPacket.json) and [receipt](AssistTwoResidualReceipt.json) dual-replay the same `g=4` proof plus 20 strict forest leaves, six absence cuts and four abundance cuts at still-open seconds. The packet uses 657 ECPP subjects; SHA-256 `eaf873b9b57e9e5e90f2824e9e4996acd0bc600d042eee4d76006a3ca5768672`. No other complete second follows:

| `g` | Original third pivot | Bare tail | Original / narrowed domain size | Strict forest heights | Arithmetic exclusions | Remaining count |
|---:|---:|---:|---:|---|---|---:|
| 2 | 105550861275108717040429323001 | 79 | 28 / 22 | 1,2,5,8,12,13 | 4,9,14,24,29,34 (absence) | 16 |
| 12 | 229833658134028065279676182929221177211826375031058023426573 | 31 | 11 / 11 | 5,8,9,10,12,13 | 14 (abundance) | 4 |
| 16 | 796889436977064689618347290220517 | 49 | 16 / 16 | 5,9 | none | 14 |
| 28 | 2551 | 285 | 63 / 63 | 4,6,10,12,16,18 | 14,74,104 (abundance) | 54 |

The receipt gives the exact original, narrowed and remaining sets for each row. In particular the `g=12` residual is exactly `[1,2,4,6]` at its third pivot.

```powershell
$r='Research/CounterexampleGuidedTheoremDiscovery'
python -I -S -B "$r/Round7/AutoAbsence.py" "$r/Round9/AssistTwoStandard.json"
python -I -S -B "$r/Round6/LowTwo.py" "$r/Round9/AssistTwoPacket.json"
# Assisted regeneration/search, requires SymPy and PARI/GP (via WSL):
python -B "$r/Round9/AssistTwo.py" pack --g 4 --workers 3
python -B "$r/Round9/AssistTwo.py" standard
python -B "$r/Round9/AssistTwo.py" direct --g 1 2 12 16 18 28 --seconds 14
python -B "$r/Round9/AssistTwo.py" nested --g 2 12 16 28 --seconds 9 --max-children 7
```
