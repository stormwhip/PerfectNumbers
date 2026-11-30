"""G/36: quantitative (3,6) first-value-2 analysis.

Pieces:
  A. exact reconstruction + independent kernel bounds (Phi_103/109/151(398581))
  B. price floors, high-Euler thresholds, EMIT-SQUARE Euler-prime bounds
  C. b-free joint size analysis (the common obstruction)
  D. h=150 Euler-one grid (alpha=1): reproduce the frozen 795 cuts, then the
     new EMIT-SQUARE q-cap consequence per cell.
All comparisons exact integers / rationals against B=10^2400.
"""
import sys
from fractions import Fraction as F
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
THREE = ROOT / 'Research' / 'AstraFinalAfternoon2400' / 'Three'
sys.path.insert(0, str(HERE.parent))          # G/ for KernelWheel
sys.path.insert(0, str(THREE))

from Prices import B, sig, vp, floor10           # noqa: E402
from CleanPrice import price2                     # noqa: E402
from Explore import CASES                         # noqa: E402
from Emitters import certificate                  # noqa: E402
from KernelWheel import kernel_bound              # noqa: E402

p, z = 398581, 1093
K_ENDPOINT = {102: 150000000000, 108: 120000000000, 150: 150000000000}

def nd(n):
    return len(str(n))

def build():
    out = {}
    for h in (102, 108, 150):
        rows = CASES['6-2-%d' % h]
        R, fixed, odd, X, S, D, spec = certificate(rows)
        assert odd == 0
        assert sig(3, 6) == z and sig(z, 2) == 3 * p
        assert spec == [(p, h + 1, D)] and X == 3 ** 6 * z ** 2 * p ** h
        assert gcd(D, 3 * z * p) == 1 and gcd(D, (h + 1) * p * (p - 1)) == 1
        assert isqrt(X) ** 2 == X and isqrt(D) ** 2 != D
        V, E = price2(rows, p)
        V = F(V)
        c = fixed[p] - vp(S, p)
        assert (c, fixed[3] - vp(S, 3), fixed[z] - vp(S, z)) == (h - 1, 5, 1)
        K0 = K_ENDPOINT[h] + 1
        XDK = X * D * K0
        # EMIT-SQUARE: q exterior, emitter base exterior to D:
        # N >= (4/5) X D K0 q^2  =>  q^2 <= 5B/(4 X D K0)
        Qext = isqrt(5 * B // (4 * XDK))
        # q exterior, emitter base inside D: X D K0 q <= N
        Qint = B // XDK
        out[h] = dict(h=h, X=X, D=D, V=V, losses=len(E), c=c, K0=K0,
                      XDK=XDK, Qext=Qext, Qint=Qint,
                      V_floor=floor10(V), V_gt_B=bool(V > B),
                      dX=nd(X), dD=nd(D), dXDK=nd(XDK),
                      dQext=nd(Qext), dQint=nd(Qint), dD_D=nd(D))
        # b-free joint bound: N >= max(V, V*D*K0/p^(2b)) for actual b
        last = max((b for b in range(c + 1) if V * D * K0 > B * p ** (2 * b)),
                   default=-1)
        out[h]['b_threshold'] = last
        out[h]['b_free_floor'] = floor10(V)
    return out

def kernel_bounds():
    res = {}
    for name, d, U in (('Phi_103(398581)', 103, K_ENDPOINT[102]),
                       ('Phi_109(398581)', 109, K_ENDPOINT[108]),
                       ('Phi_151(398581)', 151, K_ENDPOINT[150])):
        U2, n, _ = kernel_bound(p, d, U)
        assert U2 == U
        res[name] = dict(K_gt=U, candidates=n)
    return res

def grid150():
    """Reproduce the frozen 1800-cell Euler-one grid and its 795 cuts, then
    count the EMIT-SQUARE q-cap consequences.  Type strings are the frozen
    ones; 'remaining' means the cell was not cut by the frozen material."""
    import Strengthen150
    states = Strengthen150.verify()           # asserts the frozen digest
    # frozen additional 16 cells from AuxiliaryTriple150 (disjoint, verified)
    import AuxiliaryTriple150
    extra = AuxiliaryTriple150.run()
    extra = {tuple(c) for c in extra}
    remaining = [(i, j, a, t) for (i, j, a, t) in states
                 if t in ('internal Euler possible', 'exterior Euler open')]
    rem2 = [(i, j, a, t) for (i, j, a, t) in remaining if (i, j, a) not in extra]
    assert len(states) == 1800 and len(remaining) == 1021 and len(rem2) == 1005
    assert len(extra) == 16
    x = build()[150]
    Qext, Qint, D = x['Qext'], x['Qint'], x['D']
    # cell lower endpoint: q >= 2*3^a*1093^i*p^j - 1
    def lower(i, j, a):
        return 2 * 3 ** a * z ** i * p ** j - 1
    stats = dict(total=1800, frozen_remaining=1005)
    # split by type and by q-cap situation
    bytype = {'internal Euler possible': 0, 'exterior Euler open': 0}
    rigorous = []     # lower > Qint : the q-not-dividing-D sub-case is impossible
    conditional = []  # Qext < lower <= Qint : q-not-D + external emitter impossible
    noinfo = []
    for (i, j, a, t) in rem2:
        L = lower(i, j, a)
        bytype[t] += 1
        if L > Qint:
            rigorous.append((i, j, a, t))
        elif L > Qext:
            conditional.append((i, j, a, t))
        else:
            noinfo.append((i, j, a, t))
    stats['by_type'] = bytype
    stats['subcase_q_outside_D_no_external_emitter'] = len(rigorous)
    stats['subcase_q_outside_D_external_emitter_dead'] = len(conditional)
    stats['noinformation_or_internal'] = len(noinfo)
    stats['jmax_remaining'] = max(j for (i, j, a, t) in rem2)
    stats['j_ge_63'] = sum(1 for (i, j, a, t) in rem2 if j >= 63)
    stats['j_ge_126'] = sum(1 for (i, j, a, t) in rem2 if j >= 126)
    stats['j_ext_lower_min'] = min(lower(i, j, a) for (i, j, a, t) in rem2
                                   if t == 'exterior Euler open')
    stats['all_exterior_lower_gt_Qext'] = all(
        lower(i, j, a) > Qext for (i, j, a, t) in rem2
        if t == 'exterior Euler open')
    stats['all_cells_lower_le_D'] = all(
        lower(i, j, a) <= D for (i, j, a, t) in rem2)
    return stats

if __name__ == '__main__':
    data = build()
    print('== A/B/C: exact quantities ==')
    for h in (102, 108, 150):
        x = data[h]
        print('h=%3d X=%dD D=%dD XDK=%dD V_floor=%d V>B=%s b_thr=%d '
              'Qext=%dD Qint=%dD D=%dD'
              % (h, x['dX'], x['dD'], x['dXDK'], x['V_floor'], x['V_gt_B'],
                 x['b_threshold'], x['dQext'], x['dQint'], x['dD_D']))
    kb = kernel_bounds()
    for k, v in kb.items():
        print('kernel', k, 'K >', v['K_gt'], 'candidates', v['candidates'])
    print('== D: h=150 alpha=1 grid ==')
    st = grid150()
    print(st)
