"""Offline verifier for Keys7low: exact root-7 low-key domains + new exact-cell certificates.

Stdlib only (plus frozen repository kernels: Compose via PivotCheck, VerifyForest domain
kernel, NightSevenForest PrimeCheck ECPP replay).  No sympy, no factoring, no network.

Run:
  python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/Verify7low.py
"""
import gzip
import json
import sys
from hashlib import sha256
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/Seven'), str(R / 'Session20261126')]
from VerifyForest import exact_state, child_domain, C, B   # noqa: E402
from PivotCheck import exact_leaf                          # noqa: E402

B_BITS = B.bit_length()

# sigma(7^e) complete factorisations (each factor deterministically prime, < 2^64)
A_FAC = {
    4: {2801: 1},
    6: {29: 1, 4733: 1},
    10: {1123: 1, 293459: 1},
    16: {14009: 1, 2767631689: 1},
    24: {2551: 1, 2801: 1, 31280679788951: 1},
}
PIVOT = {4: 2801, 6: 4733, 10: 293459, 16: 2767631689, 24: 31280679788951}
# accepted inherited closures (frozen UnEvening2400/B Cross packet; Gemini Nov28 for 7,16)
INHERITED = {4: [337, 338, 340, 342, 344, 345], 6: [317, 318, 320, 321, 322, 324, 325],
             10: [], 24: [76, 84, 86], 16: None}   # 16 reads the frozen pack + Gemini list


def sig(p, h):
    return (p ** (h + 1) - 1) // (p - 1)


class Book:
    def __init__(self, ecpp, pock):
        self.ecpp = ecpp
        self.pock = pock
        self.done = set()

    def prime(self, p):
        assert type(p) is int and p > 2
        if p < 2 ** 64:
            assert C.pc.prime64(p), ('not 64-bit prime', p)
            return True
        if p in self.done:
            return True
        n = p
        while n >= 2 ** 64:
            rows = self.ecpp[str(n)]
            t = n
            for row in rows:
                assert row[0] == t
                t = C.pc.level(*row)
            n = t
        assert C.pc.prime64(n)
        self.done.add(p)
        return True


def pock_prime(book, p):
    """Pocklington fallback merged into Book (kept separate for clarity)."""
    if p < 2 ** 64 or str(p) in book.ecpp:
        return book.prime(p)
    rec = book.pock[str(p)]
    fac = [(int(q), int(e)) for q, e in rec['factors']]
    F = prod(q ** e for q, e in fac)
    assert (p - 1) % F == 0 and F * F > p
    for q, _e in fac:
        assert pock_prime(book, q)
    wit = {int(q): int(a) for q, a in rec['witness'].items()}
    assert set(wit) == {q for q, _e in fac}
    for q, _e in fac:
        a = wit[q]
        assert pow(a, p - 1, p) == 1
        from math import gcd
        assert gcd(pow(a, (p - 1) // q, p) - 1, p) == 1
    book.done.add(p)
    return True


def check_key(e, residual):
    A = sig(7, e)
    fac = A_FAC[e]
    assert prod(q ** c for q, c in fac.items()) == A, ('A factorisation', e)
    assert max(fac) == PIVOT[e]
    for q in fac:
        assert C.pc.prime64(q)
    dom, tail = child_domain([(7, e)], (19,), PIVOT[e])
    domain = sorted(map(int, dom))
    rows = residual['keys'][str(e)]
    assert rows['direct'] == len(domain) and rows['pivot'] == PIVOT[e]
    assert rows['tail'] == tail, ('tail', e, rows['tail'], tail)
    assert sorted(rows['domain']) == domain, ('domain', e)
    gaps = {}
    for f in domain:
        live, X, D, n = exact_state(dom[str(f)], (19,))
        assert live
        gaps[f] = B_BITS - (X * D).bit_length()
    assert rows['gap_bits'] == {str(k): v for k, v in gaps.items()}, ('gaps', e)
    return domain, gaps


def main():
    assert __debug__
    residual = json.loads((HERE / 'Residual7low.json').read_text())
    assert residual['baseline'] == '4793cb5a3b215cb25e11f051a7e8c4a1281b7575'
    domains = {}
    for e in A_FAC:
        domains[e] = check_key(e, residual)[0]
    # frozen (7,16) pack bookkeeping
    pth = R / 'FinalNight2400/LowSeven/Seven16.json.gz'
    raw = json.loads(gzip.decompress(pth.read_bytes()))
    assert set(raw) == {'p', 'e', 'pivot', 'ecpp', 'cases'}
    assert (raw['p'], raw['e'], raw['pivot']) == (7, 16, 2767631689)
    covered = sorted(map(int, raw['cases']))
    gem = [85, 102, 108]
    assert set(covered) <= set(domains[16]) and set(gem) <= set(domains[16]) - set(covered)
    inherited16 = set(covered) | set(gem)
    inherited = dict(INHERITED)
    inherited[16] = sorted(inherited16)
    # replay every new certificate
    certdir = HERE / 'certs'
    seen = set()
    counts = []
    for path in sorted(certdir.glob('*.json')):
        cert = json.loads(path.read_text())
        assert set(cert) == {'key', 'pivot', 'first', 'prefix', 'head', 'roots', 'owners',
                             'ecpp', 'pock', 'compose_bits', 'leaf_bits', 'bound_digits',
                             'source'}
        e = cert['key'][1]
        assert cert['key'] == [7, e] and e in A_FAC
        f = cert['first']
        assert cert['pivot'] == PIVOT[e] and f in domains[e]
        assert f not in inherited[e], ('claims inherited cell', e, f)
        assert (e, f) not in seen, ('duplicate', e, f)
        seen.add((e, f))
        P = [tuple(x) for x in cert['prefix']]
        assert P == [(7, e), (PIVOT[e], f)], ('prefix', e, f)
        s = C.State(P)
        assert not s.conflict
        book = Book(cert['ecpp'], cert['pock'])
        ck = lambda q: pock_prime(book, q)
        roots = cert['roots']
        owners = [tuple(x) for x in cert['owners']]
        C.validate_forest(s, roots, owners, cert['head'], ck)
        a = C.Forest(s, roots, owners, cert['head']).lower()[0]
        b = exact_leaf(P, roots, owners, cert['head'])
        assert min(a, b) > B, ('not strict', e, f, a, b)
        assert a.bit_length() == cert['compose_bits'] and b.bit_length() == cert['leaf_bits']
        used = set(book.done)
        assert used <= set(int(k) for k in cert['ecpp']) | set(int(k) for k in cert['pock'])
        counts.append((e, f, len(str(min(a, b))) - 1))
    # residual bookkeeping must match exactly
    by_key = {}
    for e, f in seen:
        by_key.setdefault(e, []).append(f)
    for e in A_FAC:
        rows = residual['keys'][str(e)]
        new = sorted(by_key.get(e, []))
        assert rows['new_closed'] == new, ('new_closed', e, rows['new_closed'], new)
        remaining = sorted(set(domains[e]) - set(inherited[e]) - set(new))
        assert rows['remaining'] == remaining, ('remaining', e)
        assert rows['inherited_closed'] == inherited[e], ('inherited', e)
        assert set(inherited[e]) <= set(domains[e])
    print('VERIFY7LOW PASS: domains %s; new exact cells %d %s; pack sha256 %s'
          % ({e: len(d) for e, d in domains.items()}, len(seen),
             sorted(seen), sha256(pth.read_bytes()).hexdigest()[:16]), flush=True)
    print('remaining: ' + '; '.join(
        '(7,%d): %d cells' % (e, len(residual['keys'][str(e)]['remaining'])) for e in A_FAC),
        flush=True)


if __name__ == '__main__':
    main()
