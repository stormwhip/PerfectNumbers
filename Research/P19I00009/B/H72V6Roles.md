# Complete h72 primary-owner height six closure

[H72V6Roles.py](H72V6Roles.py) starts from `19^30,T^12,130027^72,854308671269^6` and authenticates the [entire new source sigma](H72V6.md), all six named owners, and receiver capacities `(11,71,5)`. It replays the exact three-target named/nonlinear price and then applies the independent linear placement screens previously used for [height four](Close72V4.md). Every call receives the new exact rows, owners and receiver capacities. No prior height-four exclusion is reused on height six.

| Linear class | Exact remaining constraints |
|---|---|
| Exterior, named ordinary emitter | Zero return coordinates after paying the actual named row |
| Exterior, genuinely free ordinary emitter | Zero return pairs from 845 size/price coordinates |
| Exterior, anonymous ordinary emitter sharing a demand block | The two peeled blocks are coprime. Releasing both leaves 2,104 return pairs; holding out only the actual carrier and paying the other block's odd top-up leaves zero pairs for either carrier |
| Interior, unnamed linear Euler | The exact reciprocal and direct CRT bounds give zero positive windows from 2,784 price coordinates per block; no division scan required |

**Height six is fully excluded.** With the separately replayed [height-four and its prior packets](Close72V4.md), the exact h72 primary-height complement is now **`{2}`**. Height two and the whole h72 cell remain open. No other h72 height was tested here.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V6Roles.py
```
