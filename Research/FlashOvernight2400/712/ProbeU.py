"""Structure probe: symbolic shapes of D for the 59 rows, anonymous-block primality/composition,
mod-4 class, squarefree facts. Only statistics printed (no big integers)."""
import sys, json
from pathlib import Path
from math import gcd, prod

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path.insert(0, str(R / 'DualKeyBreakthrough2400/A/Next712'))
from Domain import space
from Local import A
C = A.C
B = 10 ** 2400
NB = R / 'DualKeyBreakthrough2400/A/Next712'
UE = R / 'UnifiedEvening2400/B'
CE = R / 'Conserved2400/E'

Q = 16148168401
T = (Q ** 13 - 1) // (Q - 1) // 13
L = 3453283


def sig(p, h):
    return (p ** (h + 1) - 1) // (p - 1)


def val(x, p):
    v = 0
    while x % p == 0:
        x //= p
        v += 1
    return v


def mr(n, rounds=24):
    """Strong probable-prime test; False => definitely composite."""
    if n < 2:
        return False
    small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small[:rounds]:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def bank_primes():
    ps = set()
    ecpp = {}
    for pth in [NB / 'Bank.json'] + [NB / n for n in ('Pack1.json', 'Pack2.json', 'Donors1.json', 'Fiber1.json', 'Fiber2.json', 'Fiber3.json', 'Transfer1.json', 'Transfer2.json')]:
        d = json.loads(pth.read_bytes())
        ps.update(d.get('primes', []))
        if 'ecpp' in d:
            ecpp.update(d['ecpp'])
    for pth in [UE / n for n in ('ExtraChains.json', 'SplitChains.json', 'GrowChains.json')] + \
               [CE / n for n in ('Chains.json', 'NextChains.json', 'Small3Chains.json')]:
        d = json.loads(pth.read_bytes())
        ecpp.update({k: v for k, v in d.items() if isinstance(v, list)})
    import gzip
    for pth in list(UE.glob('Seven-12-*.json.gz')) + list(UE.glob('Tail7-*.json.gz')):
        d = json.loads(gzip.decompress(pth.read_bytes()))
        ecpp.update(d.get('ecpp', {}))
    for pth in sorted(CE.glob('Growth-712-*.json')):
        d = json.loads(pth.read_bytes())
        ecpp.update(d.get('ecpp', {}))
        for q, z in d.get('extra', []):
            ps.add(q); ps.add(z)
    ps.update(int(k) for k in ecpp)
    return ps, ecpp


def small_primes(limit=10 ** 6):
    sieve = bytearray([1]) * limit
    sieve[0:2] = b'\x00\x00'
    i = 2
    while i * i < limit:
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
        i += 1
    return [i for i in range(3, limit, 2) if sieve[i]]


def strip_all(n, ps, sp):
    fac = {}
    u = n
    for p in sp:
        if u % p == 0:
            c = 0
            while u % p == 0:
                u //= p
                c += 1
            fac[p] = c
    for p in sorted(ps):
        if p > 10 ** 6 and u % p == 0:
            c = 0
            while u % p == 0:
                u //= p
                c += 1
            fac[p] = c
    return fac, u


def report():
    rows = space()
    res = json.loads((NB / 'Residual.json').read_bytes())
    ps, ecpp = bank_primes()
    sp = small_primes()
    print('bank primes', len(ps), 'ecpp', len(ecpp), 'small', len(sp))
    # symbolic pre-facts
    st2 = sig(T, 2)
    print('T bits', T.bit_length(), 'T mod 4', T % 4, 'sig(T,2) bits', st2.bit_length(),
          'v3', val(st2, 3), 'vL', val(st2, L), 'sig(T,2) mod 4', st2 % 4)
    a3 = val(st2, 3)
    U = st2 // (3 ** a3 * L)
    print('U12 bits', U.bit_length(), 'U12 mod 4', U % 4, 'MR(U12) probable prime?', mr(U),
          'U12 small factors<=10^6', [p for p in sp if U % p == 0][:10])
    sq = gcd(U, 1)  # placeholder
    print('sigma(L^2) factored?', [p for p in sp if sig(L, 2) % p == 0][:20])
    # 42 group U42
    sQ = sig(Q, 42)
    a43 = val(sQ, 43)
    a173 = val(sQ, 173)
    print('sig(Q,42) bits', sQ.bit_length(), 'v43', a43, 'v173', a173, 'mod 4', sQ % 4)
    U42 = sQ // (43 ** a43 * 173 ** a173)
    small42 = [p for p in sp if p <= 10 ** 6 and U42 % p == 0]
    print('U42 bits', U42.bit_length(), 'mod 4', U42 % 4, 'MR?', mr(U42),
          'small factors', small42[:10])
    # per-row strip
    print('tag | Dbits | known factors (prime:bits:cert) | U bits | U mod4 | MR(U)')
    for tag in sorted(res['remaining']):
        P = rows[tag]
        s = C.State(P)
        D = s.D
        fac, u = strip_all(D, ps, sp)
        cert = []
        for p, c in sorted(fac.items()):
            ok = p < 2 ** 64 or str(p) in ecpp
            cert.append(f'{p}:{p.bit_length()}:{"64b" if p < 2**64 else "ec" if ok else "??"}')
        print(f'{tag:12s} | {D.bit_length():5d} | {",".join(cert)} | {u.bit_length():5d} | {u%4} | {mr(u)}')


if __name__ == '__main__':
    assert __debug__
    report()
