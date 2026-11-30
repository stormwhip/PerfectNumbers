"""V independent recomputation of the Lemma I (rough-block square-completion) certificate.

Does NOT import any Research/FlashOvernight2400 module (in particular not Theory/Scan2.py
or Theory/VerifyTheory.py).  Only frozen repository inputs are read:
  Research/FlashOvernight2400/Theory/certs/Scan2.json   (certificate under review)
  Research/DualKeyBreakthrough2400/Theory/Scan.json     (frozen comparison floors)
and the key list is re-derived from the frozen ledger
  Research/DualKeyBreakthrough2400/OpenFrontier.json.

Independence strategy (different from the author):
  * cyclotomic values rebuilt by the recursive exact division identity;
  * small-prime strip rebuilt from a fresh sieve;
  * R-roughness certified by two unrelated methods:
      (i)  the arithmetic-progression trial division (prime factors of Phi_d(p) beyond
           10^5 satisfy q = 1 mod 2d because d is odd and ord_q(p)=d);
      (ii) an independent chunked primorial gcd against EVERY prime <= R, which would
           expose any factor <= R outside the progression;
  * exact square-free branch re-derived (R-rough, nonsquare, x < R^3 => squarefree);
  * Euler refund minimum re-searched from the necessary-condition characterisation
    (q = 2 p^s m - 1 | b, m odd, q > 10^5, p^s m = 1 mod d, exhaustive two-sided sweep);
  * every witness is verified by exact divisibility and the minimality scan;
  * bound h = min over the Euler positions, strict > 10^2400 bookkeeping.

Usage: python -I -S -B -X int_max_str_digits=0 ScanIndep.py [--max-keys N] [--skip-primorial]
Exit code nonzero on any mismatch.
"""
import json
import sys
from functools import cache
from math import gcd, isqrt, lcm, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CERT = ROOT / 'Research' / 'FlashOvernight2400' / 'Theory' / 'certs' / 'Scan2.json'
FROZEN = ROOT / 'Research' / 'DualKeyBreakthrough2400' / 'Theory' / 'Scan.json'
LEDGER = ROOT / 'Research' / 'DualKeyBreakthrough2400' / 'OpenFrontier.json'

B = 10 ** 2400
R = 10 ** 8
SMALL = 10 ** 5
M = 10 ** 7
R3 = R ** 3

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL ' + msg, flush=True)
    return cond


# ---------------------------------------------------------------- sieve
def build_sieve(limit):
    sv = bytearray(b'\x01') * (limit + 1)
    sv[0:2] = bytes(2)
    for i in range(2, isqrt(limit) + 1):
        if sv[i]:
            sv[i * i::i] = bytes((limit - i * i) // i + 1)
    return sv


SV = build_sieve(R)
SMALL_PRIMES = [i for i in range(2, SMALL + 1) if SV[i]]


def chunk_primorials(chunk=20000):
    """Products of consecutive chunks of ALL primes <= R (independent R-roughness test)."""
    out, cur = [], []
    for q in range(2, R + 1):
        if SV[q]:
            cur.append(q)
            if len(cur) >= chunk:
                out.append(prod(cur))
                cur = []
    if cur:
        out.append(prod(cur))
    return out


# ---------------------------------------------------------------- cyclotomic
@cache
def phi(p, d):
    x = p ** d - 1
    for k in range(1, d):
        if d % k == 0:
            x //= phi(p, k)
    return x


def first(a, mod, lo):
    return lo + (a - lo) % mod


# ---------------------------------------------------------------- Euler refund
def min_refund(x, d, p, e, cap):
    """Minimum m over candidate Euler primes q = 2 p^s m - 1 dividing x (necessary
    conditions only: m odd, q > 10^5, p^s m = 1 (mod d)).  Returns (best, witness|None).
    best == cap means no candidate with m < cap was found inside the proven search set."""
    best, wit = cap, None
    t = 1
    for s in range(e + 1):
        if 2 * t - 1 > x:
            break
        if gcd(t, d) == 1:
            inv = pow(t, -1, d)
            u = inv + d * (inv % 2 == 0)          # m = u mod 2d  <=>  m odd, p^s m = 1 mod d
            lo = max(1, (SMALL + 2 + 2 * t - 1) // (2 * t))   # q = 2 t m - 1 >= 100001
            hi = min(best - 1, (x + 1) // (2 * t))
            a = first(u, 2 * d, lo)
            if a <= hi:
                q0 = 2 * t * a - 1                # smallest candidate q
                q1 = 2 * t * hi - 1               # largest candidate q
                k0 = first(-x, 2 * t, (x + q1 - 1) // q1)
                k1 = x // q0
                nm = (hi - a) // (2 * d) + 1
                nk = max(0, (k1 - k0) // (2 * t) + 1)
                if nm <= nk:                      # enumerate the m side
                    for m in range(a, hi + 1, 2 * d):
                        if x % (2 * t * m - 1) == 0:
                            best, wit = m, (s, 2 * t * m - 1)
                            break
                else:                             # enumerate the divisor side
                    for k in range(k0, k1 + 1, 2 * t):
                        if x % k:
                            continue
                        q = x // k
                        m, r = divmod(q + 1, 2 * t)
                        if r == 0 and q > SMALL and a <= m <= hi \
                                and m % (2 * d) == u % (2 * d) and m < best:
                            best, wit = m, (s, q)
        t *= p
    return best, wit


def exhaust_below(x, d, p, e, bound):
    """True iff no candidate m < bound exists (direct exhaustive m sweep, both s forms)."""
    t = 1
    for s in range(e + 1):
        if 2 * t - 1 > x:
            break
        if gcd(t, d) == 1:
            inv = pow(t, -1, d)
            u = inv + d * (inv % 2 == 0)
            lo = max(1, (SMALL + 2 + 2 * t - 1) // (2 * t))
            hi = min(bound - 1, (x + 1) // (2 * t))
            a = first(u, 2 * d, lo)
            for m in range(a, hi + 1, 2 * d):
                if x % (2 * t * m - 1) == 0:
                    return False
        t *= p
    return True


# ---------------------------------------------------------------- one key
def run_key(p, e, primorials=None):
    A = (p ** (e + 1) - 1) // (p - 1)
    mult = {}
    blocks = []
    trials = 0
    for d in range(2, e + 2):
        if (e + 1) % d:
            continue
        x = phi(p, d)
        for r in SMALL_PRIMES:
            if x % r == 0:
                c = 0
                while x % r == 0:
                    x //= r
                    c += 1
                mult[r] = mult.get(r, 0) + c
            if x == 1:
                break
        if x == 1:
            continue
        if isqrt(x) ** 2 == x:
            continue
        # certified R-rough trial division on the prime progression q = 1 (mod 2d)
        step = 2 * d
        q = first(1, step, SMALL + 1)
        while q <= R:
            if SV[q]:
                trials += 1
                if x % q == 0:
                    c = 0
                    while x % q == 0:
                        x //= q
                        c += 1
                    mult[q] = mult.get(q, 0) + c
                    if x == 1:
                        break
            q += step
        if x == 1:
            continue
        if isqrt(x) ** 2 == x:
            continue
        exact = x < R3
        a = first(1, step, R + 1)
        a3 = a if a % 4 == 3 else a + step
        host3 = x % 4 == 3
        c = x if exact else (a3 if host3 else a)
        blocks.append(dict(d=d, x=x, c=c, exact=exact, a=a, a3=a3))
        # independent roughness audit: no prime factor <= R at all
        if primorials is not None:
            for P in primorials:
                if gcd(x, P) > 1:
                    check(False, 'key (%d,%d) block d=%d has a factor <= R outside the progression'
                          % (p, e, d))
                    break
    named = sorted(r for r, v in mult.items() if v % 2)
    namedprod = prod(named)
    check(all(SV[r] for r in named), 'key (%d,%d): every named prime is prime by sieve' % (p, e))
    base = namedprod * prod(b['c'] for b in blocks)
    opts = [base]
    euler = []
    for r in named:
        if r % 4 == 1:
            m = (r + 1) // 2
            while m % p == 0:
                m //= p
            price = max(base // r, lcm(namedprod // r, m))
            opts.append(price)
            euler.append(dict(kind='named', id=r, m=m, found=True, witness=None, price=price))
    for b in blocks:
        d, x, c, exact, a3 = b['d'], b['x'], b['c'], b['exact'], b['a3']
        if x % 4 == 3 and not exact:
            continue
        m, wit = min_refund(x, d, p, e, M)
        if exact and x % 4 == 1:
            price = max(base // x, m)
        elif exact and x % 4 == 3:
            price = max((base // x) * a3, m)
        else:
            price = max(base // c, m)
        opts.append(price)
        euler.append(dict(kind='block', id=d, m=m, found=wit is not None,
                          witness=wit, price=price))
    h = min(opts)
    lower = p ** e * A * h
    return dict(p=p, e=e, A=A, named=named, namedprod=namedprod, blocks=blocks, trials=trials,
                base=base, h=h, lower=lower, floor=len(str(lower)) - 1, euler=euler)


def main():
    assert __debug__, 'run without -O'
    cert = json.loads(CERT.read_bytes())
    frozen = {(r['p'], r['e']): r['new_floor']
              for r in json.loads(FROZEN.read_bytes())['rows']}
    led = json.loads(LEDGER.read_bytes())
    keys = sorted(tuple(map(int, k.split(','))) for k in led['KeyToShards'])
    check(len(keys) == 43, '43 ledger keys found (got %d)' % len(keys))
    check(cert['keys'] == 43 and len(cert['rows']) == 43, 'Scan2 certificate has 43 rows')
    check(cert['R'] == R and cert['M'] == M and cert['small'] == SMALL,
          'certificate parameters R/M/small match independent constants')

    # e parity: all ledger keys must have even e (so every d | e+1 is odd, which is
    # what makes q = 1 (mod 2d) for R-rough prime factors correct)
    bad = [(p, e) for p, e in keys if e % 2]
    check(not bad, 'all 43 keys have even e (so divisors d of e+1 are odd): bad=%r' % bad[:5])
    check((10 ** 2400).bit_length() == 7973,
          'B = 10**2400 has bit_length 7973 (got %d)' % (10 ** 2400).bit_length())

    prim = None
    if '--skip-primorial' not in sys.argv:
        prim = chunk_primorials()
        print('built %d primorial chunks covering every prime <= R' % len(prim), flush=True)

    maxk = None
    if '--max-keys' in sys.argv:
        maxk = int(sys.argv[sys.argv.index('--max-keys') + 1])

    rows = {(r['p'], r['e']): r for r in cert['rows']}
    n_gain = n_closed = 0
    max_gain = -10 ** 9
    checked = []
    for i, (p, e) in enumerate(keys):
        if maxk is not None and i >= maxk:
            break
        row = rows[(p, e)]
        mine = run_key(p, e, prim)
        checked.append((p, e))
        # ---- structural comparisons
        check(mine['trials'] == row['trials'],
              '(%d,%d) trial-division count %d == cert %d' % (p, e, mine['trials'], row['trials']))
        check([r for r in mine['named']] == row['named'],
              '(%d,%d) named primes %r == cert %r' % (p, e, mine['named'], row['named']))
        cblocks = [(b[0], int(b[1]), int(b[2]), bool(b[3]), int(b[4])) for b in row['blocks']]
        ablocks = [(b['d'], b['x'], b['c'], b['exact'], b['a3']) for b in mine['blocks']]
        check(ablocks == cblocks, '(%d,%d) blocks equal cert' % (p, e))
        # block coprimality (the lemma's standing hypothesis)
        for x1 in range(len(mine['blocks'])):
            for x2 in range(x1):
                check(gcd(mine['blocks'][x1]['x'], mine['blocks'][x2]['x']) == 1,
                      '(%d,%d) residual blocks pairwise coprime' % (p, e))
        # each block residual divides the small-stripped cyclotomic value with square quotient
        for b in mine['blocks']:
            d, x = b['d'], b['x']
            check((e + 1) % d == 0 and d % 2 == 1,
                  '(%d,%d) block d=%d divides odd e+1' % (p, e, d))
            q = phi(p, d)
            for r in mine['named']:
                while q % r == 0:
                    q //= r
            check(q % x == 0, '(%d,%d) d=%d residual divides stripped block' % (p, e, d))
            qq = q // x
            check(isqrt(qq) ** 2 == qq, '(%d,%d) d=%d strip quotient is a perfect square'
                  % (p, e, d))
            check(isqrt(x) ** 2 != x,
                  '(%d,%d) d=%d residual is nonsquare' % (p, e, d))
            check(b['a'] == first(1, 2 * d, R + 1) and b['a'] % (2 * d) == 1
                  and b['a3'] % (2 * d) == 1 and b['a3'] % 4 == 3
                  and b['a3'] >= R + 1, '(%d,%d) d=%d progression bounds well formed' % (p, e, d))
            if b['exact']:
                check(b['c'] == x and x < R3, '(%d,%d) d=%d exact squarefree branch'
                      % (p, e, d))
            else:
                check(b['c'] >= R + 1 and b['c'] % (2 * d) == 1,
                      '(%d,%d) d=%d non-exact bound on progression' % (p, e, d))
                if x % 4 == 3:
                    check(b['c'] % 4 == 3, '(%d,%d) d=%d 3 mod 4 bound' % (p, e, d))
        # ---- numeric comparisons
        check(mine['base'] == int(row['base']), '(%d,%d) base %d == cert %d'
              % (p, e, mine['base'], int(row['base'])))
        check(mine['h'] == int(row['h']), '(%d,%d) h %d == cert %d'
              % (p, e, mine['h'], int(row['h'])))
        check(mine['lower'] == int(row['lower']), '(%d,%d) lower bound equals cert' % (p, e))
        check(mine['floor'] == row['floor'], '(%d,%d) floor %d == cert %d'
              % (p, e, mine['floor'], row['floor']))
        # ---- certificate's own Euler entries
        cent = {(x['kind'], int(x['id'])): x for x in row['euler']}
        check(set(cent) == {(x['kind'], x['id']) for x in mine['euler']},
              '(%d,%d) Euler branch set equals cert' % (p, e))
        for ent in mine['euler']:
            ce = cent[(ent['kind'], ent['id'])]
            check(int(ce['m']) == ent['m'], '(%d,%d) Euler m matches cert (%s %d)'
                  % (p, e, ent['kind'], ent['id']))
            check(int(ce['price']) == ent['price'], '(%d,%d) Euler price matches cert (%s %d)'
                  % (p, e, ent['kind'], ent['id']))
            if ent['kind'] == 'block':
                if ent['found']:
                    s, q = ent['witness']
                    t = p ** s
                    check(q > SMALL and 2 * t * ent['m'] - 1 == q and q % (2 * ent['id']) == 1,
                          '(%d,%d) block d=%d Euler witness shape' % (p, e, ent['id']))
                    check(ent['m'] < M and exhaust_below(mine['blocks'][[b['d'] for b in mine['blocks']].index(ent['id'])]['x'],
                                                         ent['id'], p, e, ent['m']),
                          '(%d,%d) block d=%d Euler witness minimal' % (p, e, ent['id']))
                else:
                    bx = [b['x'] for b in mine['blocks'] if b['d'] == ent['id']][0]
                    check(ent['m'] == M and exhaust_below(bx, ent['id'], p, e, M),
                          '(%d,%d) block d=%d refund cap search exhaustive' % (p, e, ent['id']))
        # ---- frozen comparison / gain bookkeeping
        fz = frozen.get((p, e))
        check(row['frozen_floor'] == (None if fz is None else fz),
              '(%d,%d) frozen floor matches frozen Scan.json' % (p, e))
        gain = None if row['frozen_floor'] is None else row['floor'] - row['frozen_floor']
        check(row['gain'] == gain, '(%d,%d) gain recorded' % (p, e))
        if gain is not None:
            n_gain += gain > 0
            max_gain = max(max_gain, gain)
        # ---- global closure bookkeeping
        check(row['closed'] == (mine['lower'] > B), '(%d,%d) closed flag = lower > 10^2400' % (p, e))
        check(not row['closed'], '(%d,%d) no closure claimed (lower < 10^2400)' % (p, e))
        check(mine['floor'] < 2400 and mine['lower'] < B,
              '(%d,%d) strict non-closure: floor %d < 2400 and lower < B'
              % (p, e, mine['floor']))
        n_closed += row['closed']
        if (i + 1) % 5 == 0:
            print('  ... %d/%d keys recomputed' % (i + 1, len(keys)), flush=True)

    check(n_gain == 28, 'keys with strictly improved floor == 28 (got %d)' % n_gain)
    check(max_gain == 21, 'maximum floor gain == 21 (got %d)' % max_gain)
    check(n_closed == 0, 'zero keys closed (got %d)' % n_closed)
    targeted = [(19, 32), (31, 466), (7, 808), (19, 16), (31, 268)]
    for k in targeted:
        if k in checked:
            print('TARGET key %r: floor %d (frozen %r, gain %r)'
                  % (k, rows[k]['floor'], rows[k]['frozen_floor'], rows[k]['gain']))
    print('\nLEMMA I RECOMPUTATION: %d keys checked, gains %d, max gain %d, closures %d'
          % (len(checked), n_gain, max_gain, n_closed))
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (independent Lemma I recomputation matches certs/Scan2.json)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
