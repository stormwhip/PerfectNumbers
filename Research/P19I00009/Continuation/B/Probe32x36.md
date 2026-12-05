# First exact h32 and h36 owner-axis cuts

This standalone packet covers exact `f=12` and `h=32` or `36` for the historical key and cutoff; it assumes no new support bans. It checks that `P=854308671269` is compulsory and reconstructs the complete affordable exact spectrum separately under each original second-cell seed. Existing r6 files do not change.

| Original second cell | Exact new excluded `v_P` | Exact residual `v_P` |
|---|---|---|
| `(12,32)` | `25,29,33,37,41,45` | `1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,26,28,30,32,34,36,38,40,42,44,46` |
| `(12,36)` | `21,25,29,33,37,45` | `1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,22,24,26,28,30,32,34,36,38,40,41,42,44` |

The checker only uses deterministically authenticated prime labels from `S=130027`: at h32 the exact identity `Φ3(S)=3·7²·829·138739` and proper factors `23 | Φ11(S)` and `67·3376678933 | Φ33(S)`; at h36 it uses `6661 | Φ37(S)`. Cofactors stay anonymous. All excluded heights are odd, so the Euler prime is already fixed at `P`; `h36/P45` closes by strict odd completion, `h32/P45` by a strict two-target normalized lower bound, and the other ten by strict three-target ordinary owner pricing. The experimental paired scan of the high even heights did not prove further closures.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Probe32x36.py --accepted
```

The result is `OPEN` for both cells, with 29 and 28 exact primary-owner heights remaining. This replay uses no network, external factor service, ECM, or aggregate verifier.
