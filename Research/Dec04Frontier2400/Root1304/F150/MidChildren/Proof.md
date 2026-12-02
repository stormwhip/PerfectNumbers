# Direct exact `v_498301=24` exclusion in `(13,4):150`

The [checker](Check.py) replays the frozen [low-child packet](../LowChildren/Receipt.json) and reconstructs the open exact child `498301^24` under fixed `13^4`, `30941^150`, with canonical absences `19,7,11,31`. The [direct forest](Packet.json) uses six roots, 98 owner edges and 16 verified ECPP subjects. Its two integer recurrences agree strictly above `10^2400`, at base-10 floor 2410. No additional exact split is needed.

This takes exact-pivot coverage from 13/27 to **14/27**. The bounded comparison passes for exact exponents 22 and 28 reached floors 1935 and 1804, respectively; neither excludes the child. The prior nested residuals under exponents 12 and 16 are unchanged. No first fiber, key, or shard is closed. The [receipt](Receipt.json) and [tests](Tests.py) pin the result and check omission and witness weakening.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F150/MidChildren/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F150/MidChildren/Tests.py -v
```
