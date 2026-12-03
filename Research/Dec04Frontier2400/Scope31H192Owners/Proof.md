# Exhaustive transfer of the named `h192` roots, and one exact exclusion

The [read-only verifier](Replay.py) replays the frozen [402-cell inventory](../Scope31H192/Receipt.json) under exact `31²,331^192`. It authenticates and pools 231 distinct primes from the reviewed public h192 [factor ledger](../../FlashOvernight2400/Keys312/Factor312.json) and [harvests](../../FlashOvernight2400/Keys312/Find2.json), [including the follow-up](../../FlashOvernight2400/Keys312/Find4.json). At each exact `v₃`, every retained label is required to divide the regenerated compulsory `D` and its full valuation is recorded. The 246 cells with direct labels and seven cells receiving transfers give 253 evaluated zero-edge forests; none exceeded the cap. The strongest root-only floor was 2397 at `v₃=1388`.

The sole targeted cell, `v₃=1388`, has five forced roots `{5557,11113,83341,155569,137127637}`, each of multiplicity one in `D`. The single edge `1072825811 → 83341` means that if the owner's **actual** exponent emits the child, the recurrence must charge the child at the exact emitted valuation. At the formerly binding exponent six, `v₁₀₇₂₈₂₅₈₁₁(σ(83341^6))=1`. The child is prime and does not divide compulsory `D`. After adding the edge the minimizing owner exponent is ten; the recurrence does not treat the child as an unconditional root or presume the owner exponent stays at six. Two independent integer recurrences agree on a strict bound with base-10 floor **2437**, versus the reproducible same-cell historical floor **2314** from the [baseline ledger](../../FlashOvernight2400/Keys312/Close.json) and the root-only floor 2397. An alternate edge `29 → 83341` also yields a strict integer bound despite having floor exactly 2400; it receives no separate credit.

The [pinned receipt](Receipt.json) changes the scoped residual from **402 to 401**, closing only 1388. No h192 first fiber, key, or shard closes. The [cold tests](Tests.py) check the inventory, strictness at floor 2400, and rejection of a wrong owner.

```sh
python -I -S -B Research/Dec04Frontier2400/Scope31H192Owners/Replay.py
python -I -S -B Research/Dec04Frontier2400/Scope31H192Owners/Tests.py -v
```
