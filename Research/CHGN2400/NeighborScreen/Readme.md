# Further `(19,46).q10.f16` screening and partial h174 receipt

**No new exact cell is closed here.** The h174 packet clears both nonlinear Euler lanes and the exterior linear lane for the exact four components `19^46`, `Q46^10`, `4098026841288271^16`, and `23^174`, `Q46=(19^47−1)/18`, with bound `10^2400`. Internal linear gaps remain. Nothing here changes the [prior scoped inventory of 87](../Neighbor186/Readme.md).

## Ranked pool

[Screen.py](Screen.py) recomputes exact reserve and perimeter data for 19 canonical open heights. [Screening.jsonl](Screening.jsonl) stores the replayed scan. Nonlinear caps in that baseline are operational stopping conditions, not evidence of possible Euler bases. [Nonlinear.py](Nonlinear.py) additionally checks prime cyclotomic order before using the restriction `q≡1 (mod n)` for every prime divisor of that block. It leaves any budget-exceeding exact interval explicit. [Forecast.py](Forecast.py) clips authenticated historical divisor witnesses (through h184) and estimates dyadic CHGN costs; estimates are non-proof arithmetic on float logarithms and should not be trusted for a gap exclusion.

| Rank | Height | Linear exterior raw terms after verified parity pricing | Open nonlinear intervals (max index bits) after bounded CRT sweep | Fresh Φ11 linear gaps (max index bits) | Linear tile forecast under 512 per-gap cap |
|---:|---:|---:|---|---|---|
| 1 | 174 | **0** | 14 (64), subsequently cleared | 43 (492) | 15,347 counted, 29 gaps truncated |
| 2 | 182 | 3,662,354,606,381,362,346,330 | 2 (19) | 24 (451) | 4,081 counted, 7 truncated |
| 3 | 180 | 18,226,468,398,192,175,840,217,228,391,340,944,421,496 | 7 (30) | 30 (465) | 7,306 counted, 13 truncated |

These are conditional choices, not estimates of total proof time. `h182` has a useful 272-bit composite parity tail but bounded ECM did not split it; h180 has no cheap stronger exterior premium. At h174, switching to exact complementary progression coordinates was comparable on small intervals and did not move the central hard windows below the forecast cap. Full default high-dimensional tiling was not launched.

## Exact h174 partial results

The [replay](Partial174.py) authenticates the exact seed, reconstructs the arithmetic and all progressions, checks that all 14 missing nonlinear windows are covered by the [12,257-byte certificate](Nonlinear174.json.gz), and verifies every returned divisor using the original exact nonlinear viability checks. The windows each use one centered dimension-3 tile, SHA-256 `74915fff6598a28fbf85e93aa05dcf6fe5155d6dc2b1a16efbc34f5e8086f9ba`. The other nonlinear work is 6,985 direct/complement probes across 35 windows overall, 1,145 lifted roots, and zero raw nonlinear exterior terms.

The exterior linear result is derived from disjoint ordinary square-completion pricing. Two new fully priced blocks contain `261968569374120475321751` and `29228211639650804163601`, certified by checked base-2 Pocklington with MR64 predecessor factors, and their exact smaller factors `6551` and `15716677201`. The verified premium gains 191 bits over the baseline; the raw linear exterior terms drop from `9394576496365314916778071661520796467781189643401` to zero. The original linear internal sweep has 89 wide calls and 392,730 probes, including two exact direct 1,722-index windows in the foreign 830-bit block. No remaining foreign gap was observed. The [canonical Phi11 gap manifest](Open174.json) gives 43 ordered coordinates before the fresh linear receipt. A deliberately bounded [linear subfamily certificate](Linear174.json.gz) covers exactly zero-based indices `0–8` and `40–42`: 83 centered tiles, 728,813 compressed bytes, SHA-256 `527daeb8233ea93a79ff8dc6c91911a046dd8d706af17ba34806e476e3090cb6`. All covered intervals are checked for absence of divisors, not merely probable absence of Euler primes. The exact remaining linear gap indices are `9–39` inclusive (31 gaps).

```text
python -I -S -B Research/CHGN2400/NeighborScreen/Partial174.py
python -I -S -B Research/CHGN2400/NeighborScreen/Forecast.py 174 182 180
```
