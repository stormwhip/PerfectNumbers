# Exact second cell `(f,h)=(12,72)`

[Close72.py](Close72.py) is the standalone cold replay for this cell on the fixed `(19,30)` key and bound `10^2400`. It regenerates the parent and verifies that `854308671269` is a compulsory authenticated prime. It computes the exact affordable primary spectrum and replays the [historical high-height exclusions](H72.py), the exact primary heights [8](H72V8.py), [10](H72V10.py), [12](H72V12.py), and the full placements for primary heights [4](Close72V4.py) and [6](H72V6Roles.py).

At exact primary height 2 it independently checks the compulsory owner `40043070799` and regenerates its exact affordable spectrum. The [initial secondary split](H72V2Split.py), [reserve and generic price cuts](H72V2High.py), authenticated output certificates for [10](H72V2Child10.py), [12](H72V2Child12.py), and [14](H72V2Child14.py), and complete placement certificates for [4](Close72V2Child4.py), [6](H72V2Child6Roles.py), and [8](Close72V2Child8.py) fill the other secondary heights. At secondary height 2 the [role partition](H72V2Child2Roles.py) excludes all but the two compulsory exterior carriers; the independent [Φ13 final modular quotient](H72V2Child2Phi13Lift.py) and [Φ73 proof](H72V2Child2Phi73.py) close those carriers. Each separate proof runs in a fresh isolated Python process. Static predecessor complements are not used to grant credit: the binder requires all credited heights to be in their regenerated exact spectra, disjoint, and collectively exhaustive.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Close72.py
```

Only the final `closed:true` receipt establishes this whole second cell. No other `h` or first exponent is claimed.
