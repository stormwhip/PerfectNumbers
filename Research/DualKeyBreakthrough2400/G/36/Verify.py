"""G/36: single-entry verifier for canonical key (3,6), first value v_1093=2.

    cd <repo root>
    python -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/G/36/Verify.py

Exits 0 iff every assertion holds; writes G/36/Certificate.json.
All comparisons are exact integers / rationals against B = 10^2400.
"""
import hashlib
import json
import sys
from fractions import Fraction as F
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
THREE = ROOT / 'Research' / 'AstraFinalAfternoon2400' / 'Three'
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(THREE))

from Prices import B, sig, vp, floor10            # noqa: E402
from CleanPrice import price2                      # noqa: E402
from Explore import CASES                          # noqa: E402
from Emitters import certificate                   # noqa: E402
from KernelWheel import kernel_bound               # noqa: E402

p, z = 398581, 1093
K_ENDPOINT = {102: 150000000000, 108: 120000000000, 150: 150000000000}

def nd(n):
    return len(str(n))

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify():
    cert = {'baseline': '32fec6a0cdc70ac96ed735ed4d9f33f792b2554b',
            'key': [3, 6], 'firstValue': 2, 'shard': 'P3_I00005',
            'status': 'NON_CLOSED', 'newClosedShards': []}
    cert['frozenInputs'] = {n: sha256(THREE / n) for n in
                            ('Prices.py', 'CleanPrice.py', 'Explore.py',
                             'Emitters.py', 'TwoSided.py', 'Strengthen150.py',
                             'AuxiliaryTriple150.py')}

    # ---------- 1. elementary reconstruction ----------
    assert sig(3, 6) == z == 1093
    assert sig(z, 2) == 3 * p == 1195743
    cert['identities'] = {'sigma(3^6)': 1093, 'sigma(1093^2)': '3*398581'}

    data = {}
    for h in (102, 108, 150):
        rows = CASES['6-2-%d' % h]
        R, fixed, odd, X, S, D, spec = certificate(rows)
        assert odd == 0
        assert spec == [(p, h + 1, D)] and X == 3 ** 6 * z ** 2 * p ** h
        assert gcd(D, X) == 1 and gcd(D, 3 * z * p) == 1
        assert gcd(D, (h + 1) * p * (p - 1)) == 1      # ord_r(p) = h+1 for r|D
        assert isqrt(X) ** 2 == X                       # X square
        assert isqrt(D) ** 2 != D and pow(2, D - 1, D) != 1
        V, E = price2(rows, p)
        V = F(V)
        assert (fixed[p] - vp(S, p), fixed[3] - vp(S, 3),
                fixed[z] - vp(S, z)) == (h - 1, 5, 1)
        K0 = K_ENDPOINT[h] + 1
        XDK = X * D * K0
        Qext = isqrt(5 * B // (4 * XDK))                # (4/5)XDK q^2 <= B
        Qint = B // XDK                                  # XDK q <= B
        assert 4 * XDK * Qext ** 2 <= 5 * B < 4 * XDK * (Qext + 1) ** 2
        assert XDK * Qint <= B < XDK * (Qint + 1)
        last = max((b for b in range(h) if V * D * K0 > B * p ** (2 * b)),
                   default=-1)
        data[h] = dict(X=X, D=D, V=V, K0=K0, XDK=XDK, Qext=Qext, Qint=Qint,
                       c=h - 1, b_thr=last, dX=nd(X), dD=nd(D),
                       dXDK=nd(XDK), dQext=nd(Qext), dQint=nd(Qint),
                       V_floor=floor10(V), V_gt_B=bool(V > B))
    cert['branches'] = {str(h): dict(X_digits=d['dX'], D_digits=d['dD'],
                                     demand_p=d['c'], demand_3=5,
                                     demand_1093=1,
                                     XDK_digits=d['dXDK'],
                                     V_floor=d['V_floor'],
                                     V_gt_B=d['V_gt_B'],
                                     b_contradiction_max=d['b_thr'],
                                     Qext_digits=d['dQext'],
                                     Qint_digits=d['dQint'],
                                     q_le_D_digits=d['dD'])
                         for h, d in data.items()}
    # high-Euler layer: only h=150 has V > B
    assert not data[102]['V_gt_B'] and not data[108]['V_gt_B']
    assert data[150]['V_gt_B']
    cert['highEuler'] = {'h102': 'V=10^1711 < B: alpha>=5 NOT excluded',
                         'h108': 'V=10^1812 < B: alpha>=5 NOT excluded',
                         'h150': 'V=10^2517 > B: alpha>=5 EXCLUDED (verified)'}
    # b threshold for h=108
    assert data[108]['b_thr'] == 2 and data[102]['b_thr'] == -1

    # ---------- 2. independent kernel bounds ----------
    ker = {}
    for name, d, U in (('Phi_103(398581)', 103, K_ENDPOINT[102]),
                       ('Phi_109(398581)', 109, K_ENDPOINT[108]),
                       ('Phi_151(398581)', 151, K_ENDPOINT[150])):
        U2, n, _ = kernel_bound(p, d, U)
        assert U2 == U
        ker[name] = dict(K_gt=U, candidates=n)
    cert['kernelBounds'] = ker

    # ---------- 3. h=150 alpha=1 grid (frozen 795 cuts reproduced) ----------
    import Strengthen150
    states = Strengthen150.verify()                  # asserts frozen digest
    import AuxiliaryTriple150
    extra = {tuple(c) for c in AuxiliaryTriple150.run()}
    assert len(extra) == 16
    remaining = [(i, j, a, t) for (i, j, a, t) in states
                 if t in ('internal Euler possible', 'exterior Euler open')]
    rem2 = [(i, j, a, t) for (i, j, a, t) in remaining if (i, j, a) not in extra]
    assert len(states) == 1800 and len(remaining) == 1021 and len(rem2) == 1005
    x = data[150]
    Qext, D = x['Qext'], x['D']

    def lower(i, j, a):
        return 2 * 3 ** a * z ** i * p ** j - 1

    assert all(lower(i, j, a) <= D for (i, j, a, t) in rem2)
    ext = [(i, j, a, t) for (i, j, a, t) in rem2 if t == 'exterior Euler open']
    cut = [(i, j, a, t) for (i, j, a, t) in rem2 if lower(i, j, a) > Qext]
    assert len(ext) == 390 and all(lower(i, j, a) > Qext for (i, j, a, t) in ext)
    assert len(cut) == 538
    cert['h150_eulerOne'] = dict(
        total_cells=1800,
        frozen_cuts='545 basic + 217 source + 17 parity = 779; +16 auxiliary = 795',
        cells_remaining=1005,
        remaining_by_frozen_type={'internal Euler possible': 615,
                                  'exterior Euler open': 390},
        q_bound_external_emitter_digits=nd(Qext),
        q_bound_internal_emitter_digits=nd(x['Qint']),
        q_le_D_digits=nd(D),
        EMIT_SQUARE_kills_q_outside_D_external_emitter = len(cut),
        exterior_cells_all_killed_by_EMIT_SQUARE=390,
        residual='1005 cells; for every one at least the q|D sub-case and the '
                 'q-outside-D/internal-emitter sub-case remain open; no cell is '
                 'excluded')

    # ---------- 4. verdict ----------
    cert['verdict'] = dict(
        closed=False,
        residual=[
            'h=102 (v_398581=102): OPEN, entire layer',
            'h=108 (v_398581=108): OPEN, entire layer; only b>=3 internal p-units forced',
            'h=150 (v_398581=150): alpha>=5 EXCLUDED; alpha=1 grid has 1005 cells '
            'remaining (615 internal-Euler + 390 exterior-type), none fully excluded',
        ],
        whyNotClosed=[
            'h=102: V=10^1711 and V*D*K0=10^2294 both < 10^2400; the target supply '
            'b from the D-support is free, so min_b max(V, VDK0/p^(2b)) = V',
            'h=108: V*D*K0=10^2428 > B*p^4 forces b>=3, but for b>=3 the b-free '
            'floor is again V=10^1812',
            'h=150: alpha>=5 excluded; in the alpha=1 grid the Euler-prime q is only '
            'bounded by EMIT-SQUARE when q is outside D and emitted from outside D; '
            'the q|D sub-case (q<=D=10^841) and the q-outside-D/internal-emitter '
            'sub-case (q<10^700) are not excluded',
            'no available tool bounds b above or excludes q|D; both need new input on '
            'the anonymous block Phi_{h+1}(398581) (beyond K>endpoint) or a new '
            'abundance/parity lemma',
        ])
    return cert

if __name__ == '__main__':
    cert = verify()
    out = HERE / 'Certificate.json'
    out.write_text(json.dumps(cert, indent=1, ensure_ascii=False) + '\n',
                   encoding='utf8')
    print(json.dumps(cert, indent=1, ensure_ascii=False))
    print('\nPASS: (3,6) first-value-2 residual domain and quantitative bounds verified.')
