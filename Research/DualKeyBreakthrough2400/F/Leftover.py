"""Find the currently-unfactored cofactor of D for a given (19,46) q^6 cell,
and query factordb for its factors.  Discovery only; no proof is claimed here."""
import sys, json
from pathlib import Path
from math import prod
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
C2 = HERE.parents[1] / 'Conserved2400' / 'C' / 'Phase2'
sys.path.insert(0, str(C2))
import Other46 as O
q, g0, D = O.q, O.g0, O.D
HINTS = json.loads((C2 / 'Q46Hints.json').read_bytes())


def block_factors(z, d):
    b = dict(O.blocks(z, d - 1))[d]
    key = '%d:%d' % (z, d)
    return b, (HINTS[key] if key in HINTS else None)


def known_primes(z, f):
    """all known prime factors (with exponent) of sigma(z^f)"""
    out = {}
    for d in range(2, f + 2):
        if (f + 1) % d == 0:
            b, fac = block_factors(z, d)
            if fac is None:
                continue
            for a, h in fac:
                out[a] = out.get(a, 0) + h
    return out


def cell_leftover(f, g):
    rows = [(19, 46), (q, 6), (g0, f), (D, g)]
    st = O.C.State(rows)
    X, S, Dn = st.X, st.S, st.D
    known = {}
    for z, e in rows:
        for a, h in known_primes(z, e).items():
            known[a] = known.get(a, 0) + h
    left = Dn
    for a in known:
        while left % a == 0:
            left //= a
    return X, Dn, left, known


def fd(n):
    import requests
    r = requests.get('https://factordb.com/api', params={'query': str(n)}, timeout=60)
    r.raise_for_status()
    j = r.json()
    assert j.get('status') in ('P', 'C', 'CF', 'F', 'FF'), j.get('status')
    assert prod(int(a) ** int(h) for a, h in j['factors']) == n
    return j['status'], [(int(a), int(h)) for a, h in j['factors']]


if __name__ == '__main__':
    cells = [tuple(map(int, s.split(','))) for s in sys.argv[1:]]
    for f, g in cells:
        X, Dn, left, known = cell_leftover(f, g)
        print('cell', f, g, 'D digits', len(str(Dn)), 'leftover digits', len(str(left)),
              'leftover prime?', O.C.pc.prime64(left) if left < 2**64 else 'big', flush=True)
        if left > 1 and len(str(left)) < 700:
            st, fac = fd(left)
            print('  factordb', st, [(len(str(a)), h) for a, h in fac], flush=True)
            print('  digits', [len(str(a)) for a, h in fac], flush=True)
