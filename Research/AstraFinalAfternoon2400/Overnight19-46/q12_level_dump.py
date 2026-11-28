"""Discovery: dump the 222 q^12 level pairs with the exact quantities used by the
TenNext/Proof46 reduction, to look for stronger inside-source bounds.

For each (a,j) with a=v_19(pi+1), j=v_q(pi+1):
  lo = 2*19^a*q^j - 1                      (smallest linear Euler candidate)
  top = floor(B*k/V)                       (largest admissible pi; V = Price46.price)
  out = X*C*lo*ceil(2lo/3) <= B            (outside ordinary emitter possible)
  low = Balance.lower(q,13,j,lo,12)        (r^(h-c) >= low for an inside emitter r|C)
  inside_ok = X*C*lo*max(1,low) <= B
"""
import sys, time, json
sys.set_int_max_str_digits(0)
from pathlib import Path
R = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R/'Research/FinalNight2400/TenNext'), str(R/'Research/FinalNight2400/Ten'),
                str(R/'Research/Night2400/B'), str(R/'Research/Night2400'),
                str(R/'Research/RootFiveNext')]
from math import gcd, prod
from itertools import product
from fractions import Fraction
from Price46 import price, sig, B
from InteriorPrice import Interior
from Balance import lower

q = 70169234660105574400577005075855017842743056666917902427141
P = [(19, 46), (q, 12)]
V, Q, E, XC = price(P, [2, 4])
X, C, blocks = XC
print('price V>B', V > B, 'units', X.bit_length(), C.bit_length(), flush=True)
I = Interior({})
levels = []
expected = {j: list(range(7 if j == 6 else 0, 41 if j == 10 else 47)) for j in range(6, 11)}
tot = 0
for a, j in [(a, j) for j in range(6, 11) for a in expected[j]]:
    tot += 1
    m = 19 ** a * q ** j
    lo = 2 * m - 1
    k = 19 ** (2 * a) * q ** (4 * j)
    top = B * k // V
    low = lower(q, 13, j, lo, 12)
    out = (X * C * lo * ((2 * lo + 1) // 3) <= B)
    inside_ok = (X * C * lo * max(1, low) <= B)
    # margins: how much slack before inside becomes impossible
    ratio_bound = Fraction(B, X * C * lo * max(Fraction(1), low))
    ratio_out = Fraction(B, X * C * lo * Fraction(2 * lo, 3))
    levels.append({'a': a, 'j': j, 'lo_digits': len(str(lo)), 'top_ge_lo': top >= lo,
                   'out': bool(out), 'inside': bool(inside_ok),
                   'ratio_inside_log10': float(ratio_bound.numerator.bit_length() - ratio_bound.denominator.bit_length()) * 0.30103,
                   'low_gt1': low > 1, 'low': str(low) if low > 1 else None})
    for idx, ((p, e), b) in enumerate(zip(P, blocks)):
        if b >= lo:
            assert I(idx, p, e, b, m, lo, top, (a, j))
print('levels', tot, 'interior calls', I.calls, 'used', len(I.used))
json.dump(levels, open('q12_levels_dump.json', 'w'), indent=0)
# summarize which levels have out False
noout = [lv for lv in levels if not lv['out']]
print('out possible:', sum(1 for lv in levels if lv['out']), ' no-out:', len(noout))
print('inside impossible:', sum(1 for lv in levels if not lv['inside']))
# how many no-out levels have small inside ratio (i.e. inside nearly excluded)
import math
cand = sorted(noout, key=lambda lv: lv['ratio_inside_log10'])[:15]
for lv in cand:
    print(lv)
