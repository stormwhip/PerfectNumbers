"""G: single-entry verifier for the (3,12) residual-domain reconstruction.

Run from the repository root:

    python -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/G/Verify.py

Exits 0 iff every assertion holds; writes G/Certificate.json.

Frozen baseline: 32fec6a0cdc70ac96ed735ed4d9f33f792b2554b.
The only external code used is the frozen read-only price machine
Research/AstraFinalAfternoon2400/Three/{Prices,CleanPrice,Explore,Emitters}.py;
its file hashes are recorded in the certificate.
"""
import hashlib
import json
import sys
from fractions import Fraction as F
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
THREE = ROOT / 'Research' / 'AstraFinalAfternoon2400' / 'Three'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(THREE))

from Prices import B, sig, vp, floor10            # noqa: E402
from CleanPrice import price2                      # noqa: E402
from Explore import CASES                          # noqa: E402
from Emitters import certificate                   # noqa: E402
from KernelWheel import kernel_bound               # noqa: E402

q, p = 797161, 398581
K_ENDPOINT = {102: 150000000000, 108: 120000000000, 'C': 90000000000}

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def is_prime_trial(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True

def digits(n):
    return len(str(n))

def verify():
    cert = {'baseline': '32fec6a0cdc70ac96ed735ed4d9f33f792b2554b',
            'branchStatus': 'NON_CLOSED',
            'globalStatus': 'INCOMPLETE_FRONTIER',
            'newClosedShards': [], 'newFullKeys': []}

    # ---------- 0. frozen price-machine hashes ----------
    cert['frozenInputs'] = {name: sha256(THREE / name) for name in
                            ('Prices.py', 'CleanPrice.py', 'Explore.py', 'Emitters.py')}

    # ---------- 1. elementary identities ----------
    assert sig(3, 12) == q == 797161
    assert is_prime_trial(q)                    # trial division; sqrt < 894
    assert sig(q, 1) == 2 * p and p == 398581
    assert is_prime_trial(p)                    # trial division; sqrt < 632
    cert['identities'] = {'sigma(3^12)': q, 'sigma(797161)': '2*398581',
                          '797161_prime_by_trial': True,
                          '398581_prime_by_trial': True}

    # ---------- 2. branches A and B ----------
    ab = {}
    for h in (102, 108):
        X = 3 ** 12 * q * p ** h
        D = sig(p, h)
        F_ = q * p * D                          # odd part of sigma(X)
        assert F_ == sig(3, 12) * sig(q, 1) // 2 * sig(p, h)
        assert gcd(D, X) == 1
        assert gcd(D, (h + 1) * p * (p - 1)) == 1     # every prime r|D has ord_r(p)=h+1
        assert isqrt(D) ** 2 != D                     # D nonsquare
        assert pow(2, D - 1, D) != 1                  # D composite (Fermat remainder)
        assert q % 4 == 1                             # v_q(N)=1 is odd -> Euler q
        # the ordinary part 3^12*p^h (the Euler row 797161^1 removed) is a square,
        # which is the CORE-REFLUX hypothesis X square
        assert isqrt(3 ** 12 * p ** h) ** 2 == 3 ** 12 * p ** h
        assert (q + 1) // 2 == p
        c = h - 1                                     # p-supply demand of non-fixed rows
        # N = X*D*H, D*H square  =>  H = k*w^2  (k = squarefree kernel of D)
        ab[str(h)] = dict(digitsX=digits(X), digitsD=digits(D), demand_p=c,
                          ordinary_prefix_square=True,
                          D_nonsquare=True, D_composite=True,
                          Euler='797161^1', t='p', m=1)
    cert['A_B'] = ab

    # ---------- 3. branch C ----------
    Xc = 3 ** 12 * q ** 96
    Dc = sig(q, 96)
    assert isqrt(Xc) ** 2 == Xc               # X square
    assert gcd(Dc, 3 * q) == 1
    assert gcd(Dc, 97 * q * (q - 1)) == 1     # every prime r|Dc has ord_r(q)=97
    assert isqrt(Dc) ** 2 != Dc
    assert pow(2, Dc - 1, Dc) != 1
    assert sig(3, 12) * Dc == q * Dc          # sigma(X)=q*Dc
    assert sig(3, 12) == q and sig(q, 96) == Dc
    cert['C'] = dict(digitsX=digits(Xc), digitsD=digits(Dc), X_square=True,
                     D_nonsquare=True, D_composite=True,
                     demand_797161=95, demand_3=12,
                     Euler='exterior or inside D, unknown')

    # ---------- 4. bounded square-kernel lower bounds (replayed here) ----------
    ker = {}
    for name, b, d, U in (('Phi_103(398581)', p, 103, K_ENDPOINT[102]),
                          ('Phi_109(398581)', p, 109, K_ENDPOINT[108]),
                          ('Phi_97(797161)', q, 97, K_ENDPOINT['C'])):
        U2, n, _ = kernel_bound(b, d, U)
        assert U2 == U
        ker[name] = {'K_gt': U, 'surviving_candidates_tested': n}
    cert['kernelBounds'] = ker
    K = {102: K_ENDPOINT[102] + 1, 108: K_ENDPOINT[108] + 1, 'C': K_ENDPOINT['C'] + 1}

    # ---------- 5. price floors (frozen machine replay) ----------
    price = {}
    for h in (102, 108):
        rows = CASES['12-1-%d' % h]
        R, fixed, odd, X, S, D, spec = certificate(rows)
        V, E = price2(rows, p)
        V = F(V)
        assert odd == 1 and len(E) <= 1
        assert fixed[p] - vp(S, p) == h - 1 and D == sig(p, h)
        price[str(h)] = dict(V_floor_log10=floor10(V), losses=len(E),
                             V_gt_B=bool(V > B))
        cert.setdefault('price', {})[str(h)] = price[str(h)]
        # exact joint inequality with the forced anonymous block + kernel
        last = -1
        for b in range(0, h):
            if V * D * K[h] > B * p ** (2 * b):
                last = b
        ab[str(h)]['b_contradiction_max'] = last
        ab[str(h)]['VDK_digits'] = digits(int(V * D * K[h]))

    rows = CASES['12-96']
    R, fixed, odd, X, S, D, spec = certificate(rows)
    V = F(price2(rows, q)[0])
    assert odd == 0 and fixed[q] - vp(S, q) == 95 and D == sig(q, 96)
    cert['price']['C'] = dict(V_floor_log10=floor10(V), V_gt_B=bool(V > B))
    last = -1
    for b in range(0, 96):
        if V * D * K['C'] > B * q ** (2 * b):
            last = b
    cert['C']['b_contradiction_max'] = last
    cert['C']['VDK_digits'] = digits(int(V * D * K['C']))

    # ---------- 6. EMIT-SQUARE bound for branch C ----------
    # If q does not divide D and the emitting ordinary base r does not divide D:
    # X*D*K*q*r^h | N, sigma(r^h)>=q, and sigma(r^h)/r^h < r/(r-1) <= 5/4.
    mass = F(4, 5) * Xc * Dc * K['C']
    limit = B / mass
    qmax = isqrt(limit.numerator // limit.denominator)
    while qmax * qmax > limit:
        qmax -= 1
    assert qmax * qmax * mass <= B < (qmax + 1) ** 2 * mass
    cert['emitSquare_C'] = dict(
        hypothesis='q exterior to D and emitter base r exterior to X*D',
        bound_digits=digits(qmax), statement='q strictly below 10^%d' % digits(qmax))
    # trivial internal/inside-D bound
    triv = B // (X * D * K['C'])
    cert['emitSquare_C']['trivial_bound_digits'] = digits(triv)

    # ---------- 7. CORE-REFLUX consequences ----------
    tmax = 3 ** 12 * q ** 95
    lim = 2 * tmax * B // (Xc * K['C'])
    qb = isqrt(lim)
    while qb * qb > lim:
        qb -= 1
    cert['coreReflux'] = dict(
        AB='X square; Euler=797161^1 fixed; (q+1)/2=p, t=p, m=1: no new constraint',
        C='(q+1)/2=t*m, t|3^12*797161^95, m|H, q*D*H square; q < 10^%d (weak)' % digits(qb))

    # ---------- 8. abundance identity ----------
    for h in (102, 108):
        X = 3 ** 12 * q * p ** h
        D = sig(p, h)
        Irest = F(2) / (F(q, 3 ** 12) * F(2 * p, q) * F(D, p ** h))
        ab[str(h)]['I(N/X)_floor_log10'] = floor10(Irest)
        ab[str(h)]['I(N/X) approx 4/3'] = bool(F(4, 3) - F(1, 1000) < Irest < F(4, 3) + F(1, 1000))
    IrestC = F(2) / (F(q, 3 ** 12) * F(Dc, q ** 96))
    cert['C']['I(N/X)_floor_log10'] = floor10(IrestC)
    assert F(4, 3) - F(1, 1000) < IrestC < F(4, 3) + F(1, 1000)

    # ---------- 9. final verdict ----------
    V102 = price[str(102)]['V_floor_log10']
    V108 = price[str(108)]['V_floor_log10']
    cert['verdict'] = dict(
        closed=False,
        residual=[
            'v_797161=1, v_398581=102 (Euler 797161): OPEN',
            'v_797161=1, v_398581=108 (Euler 797161): OPEN; only b>=3 internal p-units forced',
            'v_797161=96 (anonymous Phi_97(797161), Euler exterior/unknown): OPEN',
        ],
        whyNotClosed=[
            'A: V*D*K has %d digits < 10^2400 even at b=0 (price floor 10^%d)' %
            (ab['102']['VDK_digits'], V102),
            'B: b>=3 forced (V*D*K has %d digits > 10^2400*p^4); for b>=3 no mass bound '
            'and b may be as large as the demand 107' % ab['108']['VDK_digits'],
            'C: V*D*K has %d digits; price floor 10^%d; gap 10^%d' %
            (cert['C']['VDK_digits'], cert['price']['C']['V_floor_log10'],
             digits(B // (V * Dc * K['C']))),
            'all three reduce to the anonymous blocks Phi_103/Phi_109(398581) and '
            'Phi_97(797161): their squarefree kernels are only bounded below and the '
            'exponents / supply allocations of their prime components are unbounded '
            'by the present tools',
        ])
    return cert

if __name__ == '__main__':
    cert = verify()
    out = HERE / 'Certificate.json'
    out.write_text(json.dumps(cert, indent=1, ensure_ascii=False) + '\n', encoding='utf8')
    print(json.dumps(cert, indent=1, ensure_ascii=False))
    print('\nPASS: residual-domain reconstruction and template bounds verified.')
