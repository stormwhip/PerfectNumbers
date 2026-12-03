# Two exact child exclusions at `(13,4):168`

The [parent census](../Proof.md) leaves `v30941(N)=168` open. The 29-digit prime `587062252516880486410662191647` divides `Φ13(30941)` and hence the fixed row output; its primality has an independent [ECPP chain](Registry.json). It is `3 mod 4`, so only positive even valuations are possible. Accounting for the one copy already included in the compulsory divisor product, every exponent at least 32 exceeds the budget. Of the 15 even positions `2..30`, 12 fail the direct arithmetic checks. Stock `cyclo-return` excludes two of the remaining three (`10`, `12`). The only valuation left is **6**.

The [cold replay](Replay.py) regenerates and verifies the [exact complement](Receipt.json), without reading discovery hints. Neither this first fiber nor the parent key is closed. The bounded producer trial at exponent six left 117 open leaves and is not a certificate.

```text
python -I -S -B Research/Dec04Frontier2400/Root1304/F168/Replay.py
```
