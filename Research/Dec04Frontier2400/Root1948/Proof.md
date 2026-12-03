# Canonical (19,48): exact first fibers at the largest forced prime

**The key remains open; no shard closure is claimed.** The frozen [frontier](../../../StudyDec02/OpenFrontier.json#L83-L85) associates this key with shared shard `P19_I00002`. The historical [Flash ranking](../../FlashOvernight2400/Batch/Ranking.md#L40-L43) describes bare/support coverage, and the [Dec01 forest report](../../GeminiApp20261201/OriginalProof.md#L242-L249) records a shared cyclotomic lower-bound improvement, not whole first-fiber exclusions. A bounded key/path search found no previous whole-fiber certificate at the pivot below; it is not an exhaustive audit of all historical packets.

## Compelled pivot and exact first domain

`σ(19^48) = 25331093712298112358608298832383661441230243456757362776197921`

`= 701 · 70841 · 167291881 · 51326794793 · 59406262713432872236099181572519757`.

The four smaller factors are deterministically certified by 64-bit Miller–Rabin, and the last (largest) factor `q` by the [two-level offline ECPP chain](Registry.json). The product is verified exactly and every factor occurs once. Historical lower bounds need not identify this large prime to remain valid.

Let `f=v_q(N)`. Since `σ(19^48)` is odd and divides `N` for the exact root exponent, `19^48·(σ(19^48)/q)·q^f` divides `N`. The first strict raw tail at bound `10^2400` is `f=67`. Inside that finite range the [replay](Replay.py) compares independent integer arithmetic with stock Compose: exact Euler parity, exact-row oversupply, partial abundancy, and complete odd forced-divisor size. The 25 arithmetic-live heights are exactly `1..33` except `f≡3 (mod 4)`. Equality is retained. Surviving this enumeration means only that these necessary tests do not contradict the height.

## Whole-fiber certificates

The [cold receipt](Receipt.jsonl) records four whole fibers `f=26,29,32,33` (21 remain open); the replay exited 0 in 9.285 seconds. The `f=26` tree has 5,816 closed leaves, including 295 forest leaves. The `f=26` proof uses the certified 53-digit factor `16853358064536326025969812528250278028963279228438583 | Φ₃(q)`; the verifier checks each actual occurrence in the necessary rows. Every V22 seed specifies only canonical exact `19^48`, exact `q^f`, and `N≤10^2400`; there is no additional present/absent support or Euler premise. Donor hints and candidate discovery never enter acceptance. The [focused trial log](FocusedTrials.json) records unsuccessful alternatives without treating an unfinished producer tree as a proof.

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1948/Replay.py
```
