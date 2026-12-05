# Canonical key `(7,24)` at the `10^2400` bound

**Statement proved by the [release replay](KeyProof.py).** There is no odd perfect integer `N ≤ 10^2400` with `19 ∤ N` and `v_7(N)=24`. This is exactly one canonical key, not a claim about all odd perfect integers in the size range. In particular, the other key `(7,4)` in shard `P7_I00002` is not covered by this proof. No formal ledger entry is changed.

## Exhaustion and strictness

1. The canonical prefix fixes `7^24` and excludes 19. The exact divisor sum `σ(7^24)=2551·2801·31280679788951` forces the last prime into `N`. Its primality and compulsory presence are checked in the [historical cold verifier](../../Dec04Frontier2400/Root724/Replay.py), which regenerates the directly compatible first domain and its separately strict bare-size tail. The domain is exactly `2,4,…,86`; compatibility also enforces the unique Euler component. The independently generated bare-size tail starts at exponent `176`; the intervening incompatible exponents below `176` are rejected by the exact output obligations rather than by naked size. The [historical union](../Round3/VerifySevenUnion.py) independently replays its fixed roster, closing 24 of these first heights.
2. The [assisted composer](AssistedEleven.py) replays the additional packets from disk in isolated Python, never reads a discovery factor bank or accepts a saved result as a proof, and joins only matching exact pivots, domains and tails. A verified whole-branch certificate can discharge that branch without interpreting a different partial partition. The continuation excludes an exact leaf only by independently reconstructed arithmetic or by a portable strict forest proof. Each forest validates compulsory roots, prime certificates and exact ownership conditions, and the independent integer recurrences must give the identical lower bound strictly greater than `10^2400`. The displayed decimal floor is informational only.
3. The final live scopes were under `f=2` and `f=18`. The former uses the [fixed Euler path](EulerNarrow.md), [h28 and h40 certificates](EulerExtra.md), [h42 certificate](EulerFortyTwo.md), [g18 refinements](EighteenNarrow.md) and [g18:h28 certificate](EighteenTwentyEight.md). The latter uses the [g6 exact arithmetic and forest prefix](../Round10/EighteenSixScreen.md) and the Round 11 certificates [h2 and h72](SixLastUnsplit.md), [h46](SixFortySix.md), [h60](SixUnsplit.md), and [the nested patch](SixNested.md), and the final supplements [h6:k10,k12](SixLastLow.md) and [h6:k16 plus h36](SixLastNested.md).
4. The release entry point rejects any nonempty remaining set, any incomplete first domain, or any mismatched scope. It marks the result assisted and does not claim a shard. The [frozen cold receipt](KeyProofReceipt.json) records `canonical_key_proved: true`, `remaining: []`, and 43 complete first heights. The isolated run took 1027.91 seconds.

## Reproduce

Run with Python 3.11 or later from the repository root, without `-O`. A cold replay can take several minutes; it requires only the standard library and the committed packets, not PARI, ECM, SymPy, or a network connection.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round11/KeyProof.py --workers 8
```
