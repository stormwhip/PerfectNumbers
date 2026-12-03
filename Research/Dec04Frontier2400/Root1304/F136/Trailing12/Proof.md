# Exact `v_Q=12` exclusion under `(13,4):136`

Here `Q=130499706228654658170271427`. The [checker](Check.py) replays the [prior exact exponent 10 exclusion](../Trailing10/Receipt.json), regains its residual `{6,12}`, and reconstructs the exact rows `13^4,30941^136,Q^12` with canonical absences `19,7,11,31`. It certifies the distinct factors `79,911,2237,3899767` at multiplicity one in `σ(Q^12)` and in compulsory `D`. The remaining 299-digit quotient is not treated as prime or assigned a factor structure.

The [direct forest](Packet.json) uses seven roots, 54 conditionally charged owner edges, and two ECPP subjects. Two independent integer recurrences agree on a strict bound above `10^2400`, with base-10 floor **2418**. No new subdivision or external factor service is needed for replay. The [receipt](Receipt.json) leaves **only `v_Q=6`** under this first fiber, and that branch was not searched. No first-fiber, key, or shard is closed.

The [tests](Tests.py) check the pinned residual and reject both a weakened forest and a packet trying to change the exact scope.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F136/Trailing12/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F136/Trailing12/Tests.py -v
```
