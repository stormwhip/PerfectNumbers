# One full exact exclusion under `(13,4):150`, plus two partial splits

The [checker](Check.py) replays the inherited 12 stock exclusions in the [parent receipt](../Receipt.json), independently of the evolving canonical coverage count. It then checks three nested exact domains under `498301`, forced by `30941^150`. Each nested pivot divides the compulsory output, has its own ECPP proof, and has one compulsory copy already included in the residual product.

| Exact `v_498301` | Nested forced prime | Live nested domain | Remaining |
|---:|---:|---|---|
| 12 | `33670587386901396481675354750083812003` | `2,4,6,8,10,12` | `2` |
| 16 | `18132126970886254222432971875539168655328508228949351` | `2,4,6` | `2,4` |
| 18 | `339037388200263608392786132054530037047157412640791140798749487131986146010498479` | `4` | none |

The [new packet](Packet.json) has seven exact forest leaves, with 34 embedded ECPP subjects. Two independent integer recurrences must agree on a bound strictly greater than `10^2400`. One leaf has base-10 floor exactly 2400, but its integer bound is strictly greater than the cap. The only complete new exclusion at the first pivot is `v_498301=18`, taking the inherited count from 12 to 13 of 27. No first-fiber, key, or shard credit is claimed. The [receipt](Receipt.json) pins all three nested residuals.

The bounded discovery reached floors only 1787 and 2261 for `v_498301=4,6`, so neither was split. The remaining nested branch under `v_498301=12` reached floor 2172; those under `v_498301=16` reached floors 1932 and 2261. These are not exclusions.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F150/LowChildren/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F150/LowChildren/Tests.py -v
```
