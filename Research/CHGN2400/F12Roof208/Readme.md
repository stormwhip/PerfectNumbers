# Exact q10 f12.h208 exclusion

The [standard-library replay](Replay.py) excludes simultaneously exact components `19^46`, `Q46^10`, `4098026841288271^12`, and `23^208` for odd perfect `N≤10^2400`, where `Q46=(19^47−1)/18`. It does not assume any neighboring cell or Euler placement.

The two fixed Φ13 factors `264811` and `5748025019218853644065599` occur to exponent one in the actual disjoint block partition. The replay checks their exact valuations and independently replays the [existing ECPP certificate](../F12Roof/Prime.json); the extra height-dependent factor used at h210 is **not** credited. These two fixed factors reduce the raw linear exterior from 42,253,242,785,464,463,828,780 to zero. Nonlinear replay checks 1,181 roots; the internal linear replay checks 84 wide calls and 389,123 direct probes with authenticated historical intervals, including 52 clipped h208/h204/h198 witnesses. No fresh lattice work was needed.

The scoped f12 inventory goes from 101 to **100** after this additional exact cell. No parent or lower height is claimed.

```text
python -I -S -B Research/CHGN2400/F12Roof208/Replay.py 208
```
