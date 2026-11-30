"""Weighted-price scan for the open (19,46) q^6 cells.  Uses the reviewed
FinalNight2400/TenNext/Price46 kernel (integer weighted supplier price).
"""
import sys, time, json
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'FinalNight2400' / 'TenNext'))
from Price46 import price, B
Q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
D = 1252106774386973

WEIGHTS = [(1, 2, 1, 1), (2, 4, 2, 2), (3, 6, 3, 3), (4, 8, 4, 4), (2, 4, 2, 1),
           (1, 2, 2, 2), (2, 4, 1, 1), (1, 1, 1, 1)]


def digits(V):
    return len(str(V.numerator)) - len(str(V.denominator))


if __name__ == '__main__':
    cells = [tuple(map(int, s.split(','))) for s in sys.argv[1:]]
    out = {}
    for f, g in cells:
        P = [(19, 46), (Q, 6), (A6, f), (D, g)]
        row = {}
        for w in WEIGHTS:
            t = time.time()
            V, Qv, E, XC = price(P, list(w))
            row[str(w)] = [digits(V), len(E), V > B, round(time.time() - t, 2)]
            print((f, g), w, row[str(w)], flush=True)
        out['%d,%d' % (f, g)] = row
    (HERE / 'PriceScan.json').write_text(json.dumps(out))
