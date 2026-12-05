# Generic authenticated absence masks for `(7,24)`

[AutoAbsence.py](AutoAbsence.py) verifies standard `key,first,proof,ecpp` packets, with no first-value allowlist, candidate axis list, or dependence on a previous first's packet or receipt. It regenerates the compatible first domain as well as every split. `derive_absences(rows)` may also be called by a producer given its reconstructed exact prime-power prefix. It takes only true fixed rows, not a candidate forest or a discovery factor book.

## Rule and trust boundary

For odd perfect `N≤10^2400`, with `7^24∥N` and `19∤N`, support for `3` and `5` is incompatible: if `3|N` then `3²|N` since `3≡3 mod 4`; the exact abundancy of `7^24·3²·5` exceeds 2. A positive witness for either small prime is either the exact input base or divisibility of the actual fixed-row geometric sum, tested modulo the small prime. The latter prime is odd, so division by the Euler factor 2 does not affect the criterion. The derived absence is the opposite prime. For an impossible prefix simultaneously forcing both, no absence mask is accepted as a live scope. Every node reauthenticates **all** active declarations, including inherited ones, from the current actual prefix. Prefixes start with the verified canonical root and their further exact prime bases/exponents are authenticated by the first/split enumerators. No input node can declare arbitrary arithmetic closure.

## Packet and receipt

- Plain forests `{roots,owners,head}` and plain splits `{pivot,cases}` are unchanged.
- `{absent:[p,...],forest:{roots,owners,head}}` authenticates extra absences at a leaf. `{pivot,cases,absent:[p,...]}` does the same at a split and passes them down. The list is sorted, unique, and excludes `19`, which is already an initial assumption. No inferred rule is silently applied to a node that neither declares nor inherits it.
- In the normalized receipt, `domain` and `tail` always describe the original exact domain under `(19,)`, even at descendant splits with inherited masks. `live_domain` is the narrowed counterpart. Each disappeared original child is emitted in `cases` as the verifier-generated terminal `{"strict_arithmetic":true}` and recorded separately in `absence_paths`. Supplied branches outside `live_domain` are rejected. Missing live cases enter `open_paths`; listing the entire proof as `new_complete:[f]` requires zero missing live paths and strict proofs at each supplied terminal forest. As before, each forest requires equal strict integer bounds in both recurrences. The exact ECPP subject set is enforced.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery'
python -I -S -B "$d/Round7/AutoAbsence.py" "$d/Round3/SevenF60.json"
python -I -S -B "$d/Round7/AutoAbsenceTests.py" -v
```

The unchanged Round3 fixture replays as complete `f=60` with 148 ECPP subjects. [Tests](AutoAbsenceTests.py) translate the existing [Round6 f=4 fixture](../Round6/LowFourPacket.json) into the standard schema entirely outside the verifier, and exercise local derivation both ways, malformed and unsupported masks, fake arithmetic terminals, partial masked/unmasked trees, a nested inherited split, and a complete translated proof (10 strict forest paths and 5 arithmetic leaves).
