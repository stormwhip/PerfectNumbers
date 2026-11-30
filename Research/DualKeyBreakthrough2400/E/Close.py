"""Square-completion closure test for the exact remaining (19,30) cells.

Rigorous accounting.  Fix a live exact prefix with state s (rows fixed).
For every odd prime r, v_r(S(s)) <= v_r(sigma(N)) = v_r(2N) = v_r(N), and
N = s.X * s.D * (rest) with gcd(s.X, s.D)=1, so s.base | N.  If r is not the
Euler prime then v_r(N) is even; hence for each r with v_r(s.D) odd and r not
the Euler prime, one further copy of r divides N:

        N >= s.base * prod(r : v_r(s.D) odd, r != Euler).

When the Euler prime is not pinned (fixed_euler False) at most one odd-exponent
prime can be the Euler prime, so we drop the largest one (conservative).
Unfactored cofactors: after removing every known prime factor, the remaining
integer U has all prime factors > L; if U is not a perfect square it has an
odd-exponent prime > L which is available for the completion.
"""
from pathlib import Path
import sys, json
from math import gcd, prod, isqrt
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'Research/Nov25/Compose'))
import Compose as C

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701
Q1 = 48837672001
Q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977
Q12 = 130027
Q18 = 42409
L = 10**6
NEXT_PRIME_ABOVE_L = 1000003

FIB = {'1': Q1, '2': Q2, '12': Q12, '18': Q18}
# full factorization of the fixed cofactor P_f = D0/q_f, when known
PFAC = {'1': [(24229,1),(32579,1),(886799,1),(327689,1),(10857851,1)],
        '2': [(3,1),(13,1)],
        '12': [],
        '18': []}


def prime_list(limit):
    bs = bytearray([1]) * (limit+1); bs[0:2] = b'\x00\x00'
    for i in range(2, int(limit**0.5)+1):
        if bs[i]:
            bs[i*i::i] = bytearray(len(bs[i*i::i]))
    return [i for i in range(2, limit+1)]
SMALL = prime_list(L)


def val(n, p):
    k = 0
    while n % p == 0:
        n //= p; k += 1
    return k


def split_known(D, pf):
    """known dict prime->exponent, U = remaining cofactor (factors > L)."""
    n = D; kd = {}
    for p, k in pf:
        v = val(n, p); n //= p**v; kd[p] = kd.get(p, 0)+v
    for p in SMALL:
        if n % p == 0:
            v = val(n, p); n //= p**v; kd[p] = kd.get(p, 0)+v
    return kd, n


def cell_datum(f, h):
    q = FIB[str(f)]
    st = C.State([(P,E),(T,f),(q,h)])
    kd, U = split_known(st.D, PFAC[str(f)])
    odd = sorted(p for p, k in kd.items() if k % 2)
    fixed = st.fixed_euler
    # only a prime = 1 mod 4 can be the Euler prime
    drop = 0
    if not fixed:
        cand = [p for p in odd if p % 4 == 1]
        drop = max(cand) if cand else 0
    ex = prod(p for p in odd if p != drop)
    usquare = isqrt(U)**2 == U
    # U odd; squarefree kernel k of U satisfies k = U mod 4 (s^2 = 1 mod 4).
    usable_u = (not usquare) and (fixed or U % 4 == 3)
    extra_u = NEXT_PRIME_ABOVE_L if usable_u else 1
    bound = st.base*ex*extra_u
    return dict(f=f, h=h, base=st.base, D=st.D, fixed=fixed, odd=odd, drop=drop,
                ex=ex, U=U, usquare=usquare, usable_u=usable_u, Um4=U % 4,
                extra_u=extra_u, bound=bound, closed=bound > B)


def main():
    d = json.load(open(Path(__file__).resolve().parent/'Domain.json'))
    out = {}
    total = closed = 0
    for key in ('1','2','12','18'):
        rows = []
        for h in d['fibers'][key]['H']:
            r = cell_datum(int(key), h)
            total += 1
            closed += r['closed']
            rows.append({'h': r['h'], 'closed': r['closed'],
                         'base_bits': r['base'].bit_length(),
                         'bound_bits': r['bound'].bit_length(),
                         'odd_primes': r['odd'], 'dropped_euler_candidate': r['drop'],
                         'U_bits': r['U'].bit_length(), 'U_square': r['usquare'],
                         'unknown_extra': r['extra_u']})
            tag = 'CLOSED' if r['closed'] else 'open'
            print('f=%2d h=%3d %s base_bits=%5d bound_bits=%5d ex_bits=%3d U=%5d(%s) extraU=%d'
                  % (r['f'], r['h'], tag, r['base'].bit_length(), r['bound'].bit_length(),
                     r['ex'].bit_length(), r['U'].bit_length(),
                     'sq' if r['usquare'] else 'nsq', r['extra_u']), flush=True)
        out[key] = rows
        print('== f=%d closed %d / %d' % (int(key), sum(1 for x in rows if x['closed']), len(rows)), flush=True)
    print('TOTAL', total, 'closed', closed, flush=True)
    json.dump(out, open(Path(__file__).resolve().parent/'Closure.json','w'))


if __name__ == '__main__':
    main()
