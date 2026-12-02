# Eleven exact children at `(13,4):150`

The [parent census](../Proof.md) leaves the first valuation 150 at pivot 30941 open. Inside that exact first fiber, `498301` is a certified prime dividing the compulsory divisor product. The [replay](Replay.py) regenerates all 27 directly arithmetic-compatible valuations of this pivot, and checks a strict monotone bare input tail at 303. Arithmetically live does not imply realizable.

Stock V22 replay proves 11 of those exact children, with pivot exponents `58,60,64,66,70,72,78,82,84,88,90`. The remaining 16 are published in the [replayed receipt](Receipt.json), and uncovered siblings are not represented by artificial certificate nodes. These 11 exclusions do **not** close the first fiber; parent coverage remains 66/122, the key and its singleton shard remain open.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F150/Replay.py
```
