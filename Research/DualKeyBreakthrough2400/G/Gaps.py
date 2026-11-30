"""G: exact numeric gaps used by Full.md (all exact integer / rational)."""
import sys
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'Research' / 'AstraFinalAfternoon2400' / 'Three'))
from Prices import B, sig, vp, floor10          # noqa: E402
from CleanPrice import price2                    # noqa: E402
from Explore import CASES                        # noqa: E402
from Emitters import certificate                 # noqa: E402

q, p = 797161, 398581
K = {102: 150000000001, 108: 120000000001, 'C': 90000000001}

def nd(x):
    return len(str(x))

def lead(fr, k=12):
    """First k significant decimal digits of a positive Fraction."""
    v = fr.numerator * 10 ** (k + 40) // fr.denominator
    s = str(v)
    return s[:k] + ' x10^' + str(len(str(fr.numerator)) - len(str(fr.denominator)) - 1 + 0 * k)

out = {}

for h in (102, 108):
    rows = CASES['12-1-%d' % h]
    R, fixed, odd, X, S, D, spec = certificate(rows)
    V = F(price2(rows, p)[0])
    tgt = V * D * K[h]
    out[h] = dict(V_floor=floor10(V), V_gt_B=V > B,
                  VDK_digits=nd(tgt), VDK_gt_B=tgt > B,
                  bmax=next((b for b in range(0, h) if not (tgt > B * p ** (2 * b))), h) - 1,
                  gap_at_b0=floor10(B // tgt) if tgt <= B else None)
    # bound at b=3 (branch 108) or b=0
    for b in (0, 1, 2, 3, 4, 56, 107):
        if b > h - 1:
            continue
        bt = F(tgt, p ** (2 * b))
        out[h]['b=%d' % b] = dict(digits=nd(int(bt)), gt_B=bt > B,
                                  floor_gap=floor10(B // bt) if bt <= B else None)
    # required K to force b >= b0 (i.e. V*D*K > B*p^(2*(b0-1)))
    need = {}
    for b0 in (4, 5, 10, 56, 108):
        thr = B * p ** (2 * (b0 - 1))
        # K > thr/(V*D)
        kk = thr * 1 // 1
        KD = F(V * D)
        need_K = int(thr / KD) + 1
        need['b>=%d' % b0] = nd(need_K)
    out[h]['required_K_digits'] = need
    # I(N/X)
    Irest = F(2) / (F(q, 3 ** 12) * F(2 * p, q) * F(D, p ** h))
    out[h]['I_rest'] = (str(Irest.numerator // 10 ** (nd(Irest.numerator) - 12))[:12],
                        nd(Irest.numerator), nd(Irest.denominator))

rows = CASES['12-96']
R, fixed, odd, X, S, D, spec = certificate(rows)
V = F(price2(rows, q)[0])
tgt = V * D * K['C']
out['C'] = dict(V_floor=floor10(V), VDK_digits=nd(tgt), VDK_gt_B=tgt > B,
                bmax=next((b for b in range(0, 96) if not (tgt > B * q ** (2 * b))), 96) - 1,
                gap_at_b0=floor10(B // tgt) if tgt <= B else None)
for b in (0, 1, 2, 3):
    bt = F(tgt, q ** (2 * b))
    out['C']['b=%d' % b] = dict(digits=nd(int(bt)), gt_B=bt > B,
                                floor_gap=floor10(B // bt) if bt <= B else None)
# EMIT-SQUARE bound for C
mass = F(4, 5) * X * D * K['C']
lim = B / mass
emax = isqrt(lim.numerator // lim.denominator)
while F(emax) ** 2 * mass > B:
    emax -= 1
out['C']['emit_external_digits'] = nd(emax)
out['C']['emit_trivial_digits'] = nd(B // (X * D * K['C']))
# CORE-REFLUX bound for C
tmax = 3 ** 12 * q ** 95
lim2 = 2 * tmax * B // (X * K['C'])
qb = isqrt(lim2)
while qb * qb > lim2:
    qb -= 1
out['C']['core_reflux_digits'] = nd(qb)
IrestC = F(2) / (F(q, 3 ** 12) * F(D, q ** 96))
out['C']['I_rest'] = (str(IrestC.numerator // 10 ** (nd(IrestC.numerator) - 12))[:12],
                      nd(IrestC.numerator), nd(IrestC.denominator))

import json
print(json.dumps(out, indent=1, default=str))
