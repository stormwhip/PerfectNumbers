# h78: certified disjoint descendant graft

Original seed `19^30, T^12, 130027^78`, `N≤10^2400`. [Parent](Packets/H78OwnersHigh.json) had 16 open prefixes. We ranked candidate splits on certified primes dividing the actual demand by the exact number of child heights surviving odd completion, using the minimum child mass as a tie-break. Most prefixes with top owner height 12 favor `25745632823` (or `2658631688650753`); low exceptional top heights 2, 5 and 8 favor `40043070799`. All certified cuts reconstruct the full exact exponent spectra. Native V22 searches receive no hinted bans or presumed owner valuations: only the exact rows of the specified branch. Only native `PROVED` leaves are accepted after independent stock replay. Each failed or skipped descendant search leaves a literal `open`.

One bounded run made 90 native attempts and grafted 61 complete native subtrees (1,570 closed native leaves) and 17 additional odd-completion terminals. The resulting [graft](Packets/H78Graft.json.gz) cold replays with 33 exact splits, 58 price terminals, 32 odd terminals, 61 complete native subtrees, **35 OPEN prefixes**. The three entire original prefixes `(12,5)`, `(12,8)`, `(12,9)` are excluded; the old 16 and new 35 counts are different partitions. No new whole cell. Normalized SHA-256: `41fee418f4b6ba8a97580c7e2a42ddda7b5fa494b4a046d6f1fa39e3ccfe5919`.

## Exact open complement

Use shorthand `a=v_854308671269`, `b=v_17970716453`, `c=v_25745632823`, `d=v_127`, `j=v_317`, `k=v_369222173`, `l=v_1327`. Each line denotes a union over its displayed set and omits only unfixed coordinates. All lines are disjoint.

| Open prefix | Count |
|---|---:|
| `a∈{1,2,4,5,6,8,9,10}` | 8 |
| `a=12, b∈{1,2,4}` | 3 |
| `a=12, b=6, c∈{2,4,6}` | 3 |
| `a=12, b=6, c=8, d∈{2,4,6,8}` | 4 |
| `a=12, b=6, c=8, d=10, j∈{1,2,4,5,6,8}` | 6 |
| `a=12, b=6, c=8, d=12, j=2` | 1 |
| `a=12, b=10, c=2, k=2, l∈{2,4,6,12}` | 4 |
| `a=12, b=10, c=2, k=4, j∈{1,2,4,8}` | 4 |
| `a=12, b=10, c=2, k=6, j=2` | 1 |
| `a=12, b=10, c=4, k=2, l=4` | 1 |

Cold replay and exact prefix projection from the repository root:

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Check.py Research/P19I00009/B/Packets/H78Graft.json.gz
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Prefix.py Research/P19I00009/B/Packets/H78Graft.json.gz
```

[Graft78.py](Graft78.py) is the producer only. Without `--native` it prints the ranking and performs no engine search. Discovery requires local WSL Ubuntu, the existing compiled engine, and historical hint/candidate files; cold replay does not need those assets.
