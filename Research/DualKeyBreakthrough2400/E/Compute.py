"""Generate E/Domain.json: exact remaining domain reconstruction for (19,30).

Deterministic replay from frozen baseline 32fec6a0; no factor cache, no
external discovery.  Factor *claims* (not searches) are recorded here and
re-verified by E/Verify.py.
"""
from pathlib import Path
import gzip, json, sys, time
from math import gcd, prod
ROOT = Path(__file__).resolve().parents[3]
R = ROOT/'Research'
sys.path.insert(0, str(R/'Nov25/Compose'))
sys.path.insert(0, str(R/'RootFiveNext'))
import Compose as C
import PrimeCheck as pc
from sympy import factorint, isprime

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701
HERE = Path(__file__).resolve().parent
FIB = R/'Night2400/Fibers19x30.json.gz'

F1 = [24229, 32579, 886799, 327689, 10857851, 48837672001]
Q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977
Q12 = 130027
Q18 = 42409


def live(s):
    return (not s.conflict and s.base <= B and
            prod(C.sigma(z, f) for z, f in s.rows.items()) <= 2*s.X)


def domain(P0, q):
    s = C.State(P0)
    assert live(s) and s.D % q == 0
    c = C.valuation(s.D, q)
    scale = s.base // q**c
    cells = {}
    f = c
    while scale * q**f <= B:
        if s.possible(q, f, c):
            st = C.State(list(P0) + [(q, f)])
            if live(st):
                cells[f] = st
        f += 1
    return cells, f


def cert_ok(q, rows):
    z = q
    for row in rows:
        assert row[0] == z
        z = pc.level(*row)
    assert pc.prime64(z)
    return True


def euler_cert(q, ecpp):
    rows = ecpp.get(str(q))
    if rows is None:
        return None
    cert_ok(q, rows)
    return rows


def prime_list(limit):
    bs = bytearray([1]) * (limit+1)
    bs[0:2] = b'\x00\x00'
    for i in range(2, int(limit**0.5)+1):
        if bs[i]:
            bs[i*i::i] = bytearray(len(bs[i*i::i]))
    return [i for i in range(3, limit+1, 2) if bs[i]]

SMALL = prime_list(10**6)


def smallest_factor(n):
    for r in SMALL:
        if n % r == 0:
            return r
    return None


def composite_witness(n):
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41):
        if pow(a, n-1, n) != 1:
            return a
    return None


def rough_statement(n, step, limit):
    """No prime r = 1 (mod step), r <= limit, divides n."""
    bs = bytearray([1]) * (limit+1)
    bs[0:2] = b'\x00\x00'
    for i in range(2, int(limit**0.5)+1):
        if bs[i]:
            bs[i*i::i] = bytearray(len(bs[i*i::i]))
    cnt = 0
    for r in range(2*step+1, limit+1, step):
        if bs[r] and n % r == 0:
            cnt += 1
    return cnt


def fiber(f, q, D, fac, unfactored, class_step):
    P0 = [(P, E), (T, f)]
    s0 = C.State(P0)
    assert s0.D == D
    cells, tail = domain(P0, q)
    out = {
        'f': f,
        'rows': [[P, E], [str(T), f]],
        'D': str(D),
        'D_bits': D.bit_length(),
        'base_bits': s0.base.bit_length(),
        'factorization': [[int(r), int(k)] for r, k in fac],
        'unfactored': None if unfactored is None else {
            'n': str(unfactored), 'bits': unfactored.bit_length(),
            'witness_base': composite_witness(unfactored),
            'step': class_step,
            'sieve_limit': 10**7,
            'rough_count': rough_statement(unfactored, class_step, 10**7)},
        'second_pivot': str(q),
        'H': sorted(cells),
        'tail_first_h': tail,
        'cells': [],
        'status': 'OPEN',
    }
    for h, st in sorted(cells.items()):
        sf = smallest_factor(st.D)
        out['cells'].append({
            'h': h,
            'rows': [[str(z), e] for z, e in st.rows.items()],
            'Dnew': str(st.D),
            'Dnew_bits': st.D.bit_length(),
            'base_bits': st.base.bit_length(),
            'fixed_euler': st.fixed_euler,
            'smallest_known_factor': sf,
        })
    return out


def main():
    ecpp = json.loads(gzip.decompress(FIB.read_bytes()))['ecpp']
    tcert = euler_cert(T, ecpp)
    q2cert = euler_cert(Q2, ecpp)
    print('T ecpp rows', None if tcert is None else len(tcert), flush=True)
    print('Q2 ecpp rows', None if q2cert is None else len(q2cert), flush=True)
    first, first_tail = domain([(P, E)], T)
    assert sorted(first) == [1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30]
    print('first domain', sorted(first), 'tail', first_tail, flush=True)

    # f=1: D complete
    s1 = C.State([(P, E), (T, 1)])
    D1 = s1.D
    assert D1 == prod(F1)
    fac1 = [(r, 1) for r in F1]
    t0 = time.time()
    f1 = fiber(1, 48837672001, D1, fac1, None, None)
    print('f=1 cells', len(f1['H']), 'time %.1f' % (time.time()-t0), flush=True)

    # f=2: D = 3*13*Q2
    s2 = C.State([(P, E), (T, 2)])
    D2 = s2.D
    assert D2 == 3*13*Q2
    f2 = fiber(2, Q2, D2, [(3,1),(13,1),(Q2,1)], None, None)
    f2['second_pivot_ecpp'] = q2cert
    print('f=2 cells', len(f2['H']), flush=True)

    # f=12: D = 130027 * C12
    s12 = C.State([(P, E), (T, 12)])
    D12 = s12.D
    phi13 = (T**13-1)//(T-1)
    assert D12 == phi13 and D12 % Q12 == 0
    C12 = D12//Q12
    f12 = fiber(12, Q12, D12, [(Q12,1)], C12, 26)
    print('f=12 cells', len(f12['H']), 'C12 bits', C12.bit_length(), 'witness', f12['unfactored']['witness_base'], flush=True)

    # f=18: D = 42409 * C18
    s18 = C.State([(P, E), (T, 18)])
    D18 = s18.D
    phi19 = (T**19-1)//(T-1)
    assert D18 == phi19//19 and D18 % Q18 == 0
    C18 = D18//Q18
    f18 = fiber(18, Q18, D18, [(Q18,1)], C18, 38)
    print('f=18 cells', len(f18['H']), 'C18 bits', C18.bit_length(), 'witness', f18['unfactored']['witness_base'], flush=True)

    out = {
        'key': [P, E],
        'baseline': '32fec6a0',
        'pivot': str(T),
        'pivot_is_sigma': str(C.sigma(P, E)),
        'pivot_ecpp': tcert,
        'first_domain': sorted(first),
        'first_tail_first_h': first_tail,
        'historical_closed': [4,5,6,8,9,10,13,14,16,17,20,21,22,24,25,26,28,29,30],
        'open_first': [1, 2, 12, 18],
        'fibers': {str(r['f']): r for r in (f1, f2, f12, f18)},
    }
    (HERE/'Domain.json').write_text(json.dumps(out, indent=1))
    print('wrote Domain.json', flush=True)


if __name__ == '__main__':
    main()
