# Complete first fiber `(13,4):162`

The [offline checker](Check.py) replays the unchanged [first packet](../Packet.json), which excludes nine of ten directly viable exact exponents on `Q=91998616914358797412871`. The only remaining exponent is `v_Q=10`, with fixed `13^4,30941^162` and canonical absences `19,7,11,31`.

The new factor hint `5646949116185553661` is independently certified by deterministic 64-bit primality and exact divisibility. Both it and 3917 occur once in `σ(Q^10)` and in the regenerated compulsory product `D`. These are output multiplicities, **not** exact valuations in `N`. The remaining 208-digit quotient is not used as a prime or assigned a factor structure.

The [new direct forest](Packet.json) has four roots, 67 owner edges, and 12 proof-grade ECPP subjects. Two independent integer recurrences agree on a strict lower bound with base-10 floor **2402**, above `10^2400`. The optional exact split on the new prime has domain `{4,6,12}` and bare tail 28 with one prepaid copy; no split was needed for the proof. The [pinned receipt](Receipt.json) closes first fiber 162, not the canonical key or any shard.

The [tests](Tests.py) cover pinned composition, an empty split preserving all three descendants, and rejection of the weakened forest with all owner edges removed.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F162/Trailing10/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F162/Trailing10/Tests.py -v
```
