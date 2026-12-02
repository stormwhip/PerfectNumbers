# Exact second-pivot splits for residual (7,24)

The [parent replay](../Replay.py) reconstructs 43 first values for `t = 31280679788951`; [its receipt](../Receipt.json) excludes 15 before this experiment. This packet works only on disjoint residual first values. It uses a complete split on one **certified** forced prime in each targeted first fiber, charging each surviving exact child with its own forest. The [verifier](Check.py) reconstructs exact domains, including the strict bare-size tail, and replays both integer recurrences and all embedded ECPP. A packet missing any directly live child is partial and contributes zero first-fiber credit. The verifier regenerates the exact parent domain and replays the 12 parent forests to guard against overlap; the three historical exclusions are independently replayable via the parent verifier.

| First `f` | Second pivot | Exact split exclusions | Exact children still open |
|---:|---|---:|---|
| [16](Split16.json) | 82-digit prime | 4 / 4 | — |
| [28](Split28.json) | 292-digit prime | 2 / 2 | — |
| [66](Split66.json) | `1081537858538993882401847` | 5 / 6 | 2 |
| [72](Split72.json) | `1134853729106165863591` | 3 / 5 | 4, 6 |
| [78](Split78.json) | `2551` | 16 / 17 | 2 |
| [82](Split82.json) | `2551` | 10 / 10 | — |

The `f=82, v_2551=2` limiting child uses `20933428948889`, a new divisor found by ECM; the verifier independently checks its primality and forced divisibility. Likewise `33966141799` improves the probe at `f=78` but does not close its last child. The targeted split at `f=22` failed on both children `{1,2}` (search floors 1267, 2135), despite the 297-digit pivot and a bare tail at 7. Discovery-only extended attempts also had floors 2171 at `(66,2)`, 2330/2355 at `(72,4/6)`, and 2353 at `(78,2)`. These are the attained lower bounds of selected forests, not impossibility limits for stronger methods.

## Whole-key economics

This is a promising *local* tactic: six of the seven targeted first fibers yield 40 checked second-pivot leaves, but only three additional complete first fibers. That moves the key to **18/43** with **25 open**; at the low end, the single-forest controls for `f=2,4,6` reached only floors 173, 350, 461. The exact split route is therefore not evidence for a short whole-key closure, and even a whole-key result here cannot by itself close shared shard `P7_I00002`. For cheap first-fiber output, previously demonstrated controls such as the [19,2 high-end V22 batch](../../Root1902/Proof.md) delivered six complete first fibers from forty four-second attempts, then six more with selected hints. For shard advancement, prioritize a near-closing **singleton** key if available; the [7,10 comparison receipt](../../Root710/Receipt.json) still has 72 residuals, so switching to that key solely for complete closure is not obviously cheaper. These cohorts are targeted and not directly comparable success-rate estimates.

```sh
python -I -S -B Research/Dec04Frontier2400/Root724/Novel/Check.py --compare
python -I -S -B Research/Dec04Frontier2400/Root724/Novel/Tests.py -v
```

The [cold receipt](FinalReceipt.json) supplies exact child domains, floors, proof hashes, remaining first values and zero shard claims. [SplitProbe.py](SplitProbe.py) and [Assemble.py](Assemble.py) are discovery utilities; they may use external factoring hints, but none is needed on the acceptance path.
