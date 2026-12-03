# One exact descendant of `(13,4):166`

This [packet](Forest.json) excludes only the exact child with fixed `13^4`, `30941^166`, `17524520117257100848430454128587^6`, `1401893420449242755720400276112069^1`, and `33549059558432987^4`. The [checker](Check.py) first replays the unchanged [parent partial certificate](../Receipt.json), then reconstructs each exact domain along this single path and requires that the target child was open.

A targeted forest constructed from the previously found eight forced roots and reusable owner labels compacted to 32 owner edges. The two independent exact integer recurrences agree on a strict lower bound with base-10 floor **2403**. The proof verifies five embedded ECPP subjects and does not need the discovery donor bank.

Under the exact exponent `1` on `1401893420449242755720400276112069`, only exponent `6` on `33549059558432987` remains. The other two residual cells under exact exponent `2` on `1401893420449242755720400276112069` are unchanged. No first-fiber, key, or shard credit is claimed.

The [receipt](Receipt.json) pins the result and the [tests](Tests.py) check the residual and reject a witness whose owner edges were removed.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/NextEven/ResidualA6Z1K4/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/NextEven/ResidualA6Z1K4/Tests.py -v
```
