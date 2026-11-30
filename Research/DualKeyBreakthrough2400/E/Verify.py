"""Independent replay of the exact (19,30) remaining-domain certificate.

Run from the repository root:

    python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/E/Verify.py

Stdlib only (the frozen baseline modules Compose/PrimeCheck are stdlib).  The
script re-derives, from the single frozen input `T = sigma(19^30)`:

  * the bare first-pivot domain of (19,30) and its monotone size tail;
  * for each of the four open first fibers f = 1,2,12,18 the exact second-pivot
    domain H_f (complete admissible valuation set, not a maximum) and, for
    every cell, the exact residual State (rows, D, base, Euler placement);
  * the factorisation / compositeness / roughness claims behind D_f;
  * the square-completion closure lemma and every closed cell;
  * a full replay of the frozen Night2400 packet that closes the other 19
    first fibers (baseline evidence, no discovery dependency).

Nothing here uses a probable prime or an uncertified composite for exclusion:
every prime is either < 2^64 (deterministic Miller-Rabin) or carries an ECPP
chain replayed by the frozen `PrimeCheck.level` verifier.
"""
from pathlib import Path
import gzip
import json
import sys
from math import gcd, prod, isqrt

ROOT = Path(__file__).resolve().parents[3]
R = ROOT/'Research'
sys.path.insert(0, str(R/'Nov25/Compose'))
sys.path.insert(0, str(R/'RootFiveNext'))
import Compose as C
import PrimeCheck as pc

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701
HERE = Path(__file__).resolve().parent
FIB = R/'Night2400/Fibers19x30.json.gz'

Q1 = 48837672001
Q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977
Q12 = 130027
Q18 = 42409
PIVOT = {'1': Q1, '2': Q2, '12': Q12, '18': Q18}
PFAC = {'1': [(24229,1),(32579,1),(886799,1),(327689,1),(10857851,1)],
        '2': [(3,1),(13,1)],
        '12': [],
        '18': []}
BOUND_L = 10**6
NEXT_ABOVE_L = 1000003


def live(s):
    return (not s.conflict and s.base <= B and
            prod(C.sigma(z, f) for z, f in s.rows.items()) <= 2*s.X)


def domain(P0, q):
    """Every admissible exact exponent f of prime q at prefix P0 that stays live."""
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


def proven_prime(q, certs):
    if q < 2**64:
        assert pc.prime64(q), ('composite trivial factor', q)
        return True
    rows = certs.get(str(q)); assert rows, ('missing ECPP', q)
    z = q
    for row in rows:
        assert row[0] == z, ('broken ECPP chain', q)
        z = pc.level(*row)
    assert pc.prime64(z), ('ECPP terminus not prime', q)
    return True


def prime_list(limit):
    bs = bytearray([1]) * (limit+1)
    bs[0:2] = b'\x00\x00'
    for i in range(2, int(limit**0.5)+1):
        if bs[i]:
            bs[i*i::i] = bytearray(len(bs[i*i::i]))
    return [i for i in range(2, limit+1)]


def val(n, p):
    k = 0
    while n % p == 0:
        n //= p; k += 1
    return k


def closure(rows, certs):
    """Square-completion lower bound for one live exact cell (see Report.md)."""
    fds = [(int(z), int(e)) for z, e in rows]
    st = C.State(fds)
    f = fds[1][1]                       # second row is T^f
    key = '1' if f == 1 else ('2' if f == 2 else ('12' if f == 12 else '18'))
    kd = {}
    n = st.D
    for p, k in PFAC[key]:
        v = val(n, p); assert v >= k
        n //= p**v; kd[p] = kd.get(p, 0)+v
    for p in SMALL:
        if n % p == 0:
            v = val(n, p); n //= p**v; kd[p] = kd.get(p, 0)+v
    U = n
    odd = sorted(p for p, k in kd.items() if k % 2)
    fixed = st.fixed_euler
    drop = 0
    if not fixed:
        cand = [p for p in odd if p % 4 == 1]   # only =1 mod 4 can be Euler
        drop = max(cand) if cand else 0
    ex = prod(p for p in odd if p != drop)
    usquare = isqrt(U)**2 == U
    usable = (not usquare) and (fixed or U % 4 == 3)
    extra = NEXT_ABOVE_L if usable else 1
    return st, st.base*ex*extra > B


def main():
    assert __debug__, 'run with assertions enabled'
    cd = json.loads((HERE/'Domain.json').read_text())
    cc = json.loads((HERE/'Closure.json').read_text())
    assert cd['key'] == [P, E] and cd['baseline'] == '32fec6a0'

    global SMALL
    SMALL = prime_list(BOUND_L)
    SMALLSET = set(SMALL)

    certs = {str(T): cd['pivot_ecpp'], str(Q2): cd['fibers']['2']['second_pivot_ecpp']}

    # ---- (1) sigma(19^30)=T prime -------------------------------------
    assert C.sigma(P, E) == T == int(cd['pivot']) == int(cd['pivot_is_sigma'])
    proven_prime(T, certs)
    print('PASS  sigma(19^30) = T = 243270...9701, proven prime by ECPP', flush=True)

    # ---- (2) bare first-pivot domain and size tail --------------------
    bare, tail = domain([(P, E)], T)
    assert sorted(bare) == cd['first_domain'], sorted(bare)
    assert tail == cd['first_tail_first_h'] == 62
    assert len(bare) == 23 and len(cd['historical_closed']) == 19
    assert sorted(cd['open_first']) == [1, 2, 12, 18]
    assert sorted(bare) == sorted(cd['historical_closed'] + cd['open_first'])
    print('PASS  bare first domain = 23 exact values, monotone size tail from 62', flush=True)

    # ---- (3) per-fibre exact reconstruction ---------------------------
    totals = [0, 0]
    for key in ('1', '2', '12', '18'):
        f = int(key); q = PIVOT[key]; rec = cd['fibers'][key]
        assert rec['f'] == f and int(rec['second_pivot']) == q
        s0 = C.State([(P, E), (T, f)])
        D = s0.D
        assert str(D) == rec['D'] and D.bit_length() == rec['D_bits']
        assert s0.base.bit_length() == rec['base_bits']
        fac = [(int(r), int(k)) for r, k in rec['factorization']]
        known = 1
        for r, k in fac:
            proven_prime(r, certs)
            known *= r**k
        unf = rec['unfactored']
        if unf is None:
            assert known == D, ('factorisation incomplete', f)
        else:
            Cn = int(unf['n'])
            assert known*Cn == D and Cn.bit_length() == unf['bits']
            a = unf['witness_base']
            assert pow(a, Cn-1, Cn) != 1, ('compositeness witness fails', f)
            # excluded small-prime classes: r = 1 mod step (r != index prime)
            step = unf['step']
            assert step == (26 if f == 12 else 38)
            lim = unf['sieve_limit']
            bs = bytearray([1])*(lim+1); bs[0:2] = b'\x00\x00'
            for i in range(2, int(lim**0.5)+1):
                if bs[i]:
                    bs[i*i::i] = bytearray(len(bs[i*i::i]))
            cnt = sum(1 for r in range(2*step+1, lim+1, step) if bs[r] and Cn % r == 0)
            assert cnt == 0 == unf['rough_count']
            # the only possible small prime divisor off the r=1 mod step class
            idx = 13 if f == 12 else 19
            assert Cn % idx != 0, ('index prime divides unfactored part', f)
        cells, tail2 = domain([(P, E), (T, f)], q)
        assert sorted(cells) == rec['H'], (f, sorted(cells))
        assert tail2 == rec['tail_first_h']
        byh = {int(c['h']): c for c in rec['cells']}
        assert sorted(byh) == sorted(cells)
        for h, st in sorted(cells.items()):
            c = byh[h]
            assert c['rows'] == [[str(z), e] for z, e in st.rows.items()]
            assert c['Dnew'] == str(st.D) and c['Dnew_bits'] == st.D.bit_length()
            assert c['base_bits'] == st.base.bit_length()
            assert c['fixed_euler'] == st.fixed_euler
            sf = c['smallest_known_factor']
            if sf is None:
                assert all(st.D % r for r in SMALL)
            else:
                assert sf in SMALLSET and st.D % sf == 0
                assert all(st.D % r for r in SMALL if r < sf)
        totals[0] += len(cells)
        print('PASS  f=%-2d D=%d bits, exact second-pivot set |H_f|=%d, tail from %d, '
              'all %d cells reconstructed' % (f, D.bit_length(), len(cells), tail2, len(cells)), flush=True)

    # ---- (4) square-completion closures -------------------------------
    closed = 0
    got = []
    for key in ('1', '2', '12', '18'):
        rec = cd['fibers'][key]
        verdicts = {int(r['h']): bool(r['closed']) for r in cc[key]}
        assert sorted(verdicts) == sorted(rec['H'])
        for h in sorted(rec['H']):
            st, ok = closure([(str(z), e) for z, e in
                              C.State([(P, E), (T, int(key)), (PIVOT[key], h)]).rows.items()], certs)
            assert ok == verdicts[h], ('closure mismatch', key, h)
            if ok:
                closed += 1; got.append((int(key), h))
    assert closed == 4, closed
    assert sorted(got) == [(1, 106), (12, 140), (18, 104), (18, 105)], got
    print('PASS  square-completion lemma closes 4 of %d cells: %s' % (totals[0], got), flush=True)
    assert totals[0] == 53+11+70+80 == 214

    # ---- (5) frozen packet closes the other 19 first fibres ------------
    sys.path.insert(0, str(R/'Night2400'))
    from VerifyFibers import verify as verify_packet
    rep = verify_packet(FIB)
    assert rep['domain'] == cd['first_domain']
    assert rep['covered'] == sorted(cd['historical_closed'])
    assert rep['open'] == [1, 2, 12, 18]
    print('PASS  frozen Night2400 packet: 19 first fibres closed, open = [1,2,12,18] '
          '(%d forests/splits/price)' % sum(rep['counts_forest_split_direct_price']), flush=True)

    print(flush=True)
    print('STATUS: exact key (19,30) is NOT closed.', flush=True)
    print('  23 bare first-pivot values; 19 closed by the frozen packet;', flush=True)
    print('  4 open first fibres 1,2,12,18 decomposed into 214 exact live cells;', flush=True)
    print('  4 of those cells are closed here by the square-completion lemma;', flush=True)
    print('  210 cells remain open, each registered exactly (rows, D, base).', flush=True)
    print('No probable-prime and no uncertified-composite exclusion is used.', flush=True)


if __name__ == '__main__':
    main()
