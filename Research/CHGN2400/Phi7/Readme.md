# Three exact q10 f6 exclusions using a certified Φ7 factorization

The [cold replay](Replay.py) excludes the exact components `19^46`, `Q46^10`, `4098026841288271^6`, and `23^h` in an odd perfect `N≤10^2400`, separately at h256, h250 and h248. Here `Q46=(19^47−1)/18`. No other height or Euler location is assumed.

The relevant Φ7 block is the product of `1053179` and the 292-bit prime `4497245551433527306026579521139718826613893280482327198553058235724393299965898347288163`. The [seven-row ECPP certificate](Prime.json) was generated locally by PARI and is replayed by the repository's [exact standard-library primality checker](../../ProofTreeV22/BigPrime.py). Replay checks the product, distinct valuations and actual disjoint block support at each seed before charging square completion. The new price replaces the weaker price for that block, rather than charging both. The canonical certificate SHA-256 is `ce42e6ea82ef04abc7b2d2cdf16cd5430067be277ff45ad34717788c3e9400ca`.

| Exact height | Nonlinear roots | Wide linear calls | Direct probes | Historical h212 / h210 direct | Raw linear exterior before → after |
|---:|---:|---:|---:|---:|---:|
| 256 | 1,196 | 35 | 26 | 136 / 2 | 114085220412110708746733230473224996 → 0 |
| 250 | 1,217 | 42 | 28 | 191 / 3 | 5326828224767440482868852716340285164764764458959913784274 → 0 |
| 248 | 1,227 | 45 | 28 | 210 / 3 | 502967628274031213585843050497533547716530426191358583036 → 0 |

Internal coverage uses only the authenticated historical [progression reader](../../ProofTreeV22/Lattice210.py) and bounded direct enumeration; no fresh lattice discovery or later f16 archive was used. All three bundled cold replays took about 7.2 seconds total. The [scoped inventory](Inventory.py) has 114 frozen f6 heights with no V22 overlap; these three leave **111**. This does not close the f6 row or q10 parent.

The same validated pricing still leaves `113609357490015206` raw exterior terms at f6.h240. Earlier diagnostics using the established f4 Φ5 price leave `85563639181082934348` at f4.h262 and `1392700721078947460476443` at f4.h258. At f2.h282 a complete Φ3 split (3, 17958013, 23831303707, 13080437184181) yields `700314668690994239546714156` raw terms; at f8.h240 the additional factor `17958013` yields `1022850058592107557716341153982`. None of these diagnostic heights is claimed.

```text
python -I -S -B Research/CHGN2400/Phi7/Replay.py 256 250 248
python -I -S -B Research/CHGN2400/Phi7/Inventory.py
```
