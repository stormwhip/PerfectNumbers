"""Standalone exact checker for the six disclosed AOE-3 support guards.

No exact root row, source key, support oracle or solver import is used to check
abundancy. Shard/ledger binding and pivot arithmetic are separate entry points.
"""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import gcd, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
R = REPO / 'Research'
BOUND = 10**2400
SHARD = 'P19_I00000'
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
BASE = ((3, 2), (19, 2), (127, 2))
SUPPORTS = ((5, 7), (5, 11, 13), (5, 11, 17), (5, 11, 17, 23, 29),
            (5, 13, 17, 23, 29), (5, 11, 23, 29, 31))


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def prime_small(p):
    return type(p) is int and 3 <= p <= 1_000_000 and p % 2 == 1 and all(
        p % q for q in range(3, isqrt(p)+1, 2))


def sigma(p, e):
    return (p**(e+1)-1)//(p-1)


def vp(n, p):
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e


def ordinary_floor(p):
    return 2 if p % 4 == 3 else 1


def factors(rows):
    return prod(Fraction(sigma(p, e), p**e) for p, e in rows)


def normalized_rows(raw):
    require(type(raw) is list and 0 < len(raw) <= 12, 'invalid valuation row list')
    require(all(type(r) is list and len(r) == 2 and prime_small(r[0]) and
                type(r[1]) is int and 1 <= r[1] <= 120 for r in raw), 'invalid valuation row')
    rows = tuple(map(tuple, raw))
    require(tuple(sorted(rows)) == rows and len({p for p, _ in rows}) == len(rows),
            'unordered or duplicate valuation bases')
    return rows


def semantic_id(rows):
    payload = ['AOE3_ABUNDANCE_GE1', 2400, rows, [], []]
    return sha256(json.dumps(payload, separators=(',', ':')).encode('ascii')).hexdigest()


def check_guard(c):
    require(type(c) is dict and set(c) == {'id', 'E_ge', 'E_eq', 'F_ban', 'fraction'},
            'unsupported or missing guard field')
    require(c['E_eq'] == [] and c['F_ban'] == [], 'this checker accepts abundance-only lower bounds')
    rows = normalized_rows(c['E_ge'])
    value = factors(rows)
    require(value > 2, 'strict excess not proved from guard alone')
    require(c['fraction'] == str(value), 'incorrect claimed witness')
    require(c['id'] == semantic_id(rows), 'incorrect semantic ID')
    return rows, value


def implies(lo, rows):
    return all(lo.get(p, 0) >= e for p, e in rows)


def load_guards():
    data = read(HERE/'Guards.json')
    require(set(data) == {'schema', 'bound_digits', 'records'} and
            data['schema'] == 'AOE3_ABUNDANCE_GE1' and data['bound_digits'] == 2400,
            'wrong guard bank schema or bound')
    guards = tuple(check_guard(c) for c in data['records'])
    expected = tuple(tuple(sorted((*BASE, *((p, ordinary_floor(p)) for p in s)))) for s in SUPPORTS)
    require(tuple(rows for rows, _ in guards) == expected, 'inventory differs from the six disclosed supports')
    return guards


def family():
    # Original canonical shard generator and an early audited manifest agree.
    p = 19
    cap = 0
    power = 1
    while power <= BOUND//p:
        power *= p
        cap += 1
    options = [i-1 for i in range(3, cap+2, 2) if prime_small(i)]
    shard = dict(root=p, index=0, count=len(options), exponent=options[0], exact=False, id=SHARD)
    audited = [s for s in read(R/'TeichmullerValuation/Audit2400.json')['open_manifest'] if s['id'] == SHARD]
    require(audited == [shard] and shard['exponent'] == 2 and shard['count'] == 287,
            'original divisor shard mismatch')
    keys = tuple((19,e) for e in (2,8,14,20,32))
    for path in (REPO/'Research/P7I00007/OpenFrontier.json', REPO/'StudyDec02/Key11x6/OpenFrontier.json'):
        ledger = read(path)
        forward = tuple(sorted(map(tuple, ledger['ShardRemainders'][SHARD])))
        inverse = tuple(sorted(tuple(map(int, k.split(','))) for k, shards in ledger['KeyToShards'].items()
                               if SHARD in shards))
        require(keys == forward == inverse, 'ledger mismatch: '+str(path))
    phi = sigma(19, 2)
    require(phi == 3*127 and all(prime_small(q) and q % 4 == 3 for q in (3,19,127)),
            'shared factorization or parity mismatch')
    emissions = {}
    for q, e in keys:
        n = e+1
        require(q == p and e >= 2 and e <= cap and e % 2 == 0 and n % 3 == 0 and
                sigma(p,e) == phi*sum(p**(3*j) for j in range(n//3)), 'geometric lifting premise fails')
        s = sigma(q,e)
        vals = (vp(s,3), vp(s,127))
        require(all(v >= 1 for v in vals), 'missing shared required factors')
        emissions[e] = vals
    return keys, emissions


def pivot_matches(lo, exact, bans, h):
    return (lo.get(3, 0) >= 6 and exact.get(398581) == h and
            {7, 11, 13, 19, 31} <= set(bans))


def pivots():
    p = 398581
    require(all(prime_small(q) for q in (*ORDER, 1093, 797161, p)), 'invalid pivot prime')
    ban = tuple(sorted(ORDER[:ORDER.index(3)]))
    require(sigma(3,6) == 1093 and sigma(1093,2) == 3*p and
            sigma(3,12) == 797161 and sigma(797161,1) == 2*p, 'pivot propagation mismatch')
    scoped = {6: read(R/'FlashOvernight2400/Keys3/Residual36.json'),
              12: read(R/'FlashOvernight2400/Keys3/Residual312.json')}
    require(scoped[6]['key'] == [3,6] and scoped[12]['key'] == [3,12], 'wrong residual keys')
    require(all(row[0] != p for row in scoped[12]['branches']['C']['rows']) and
            sigma(797161,96) % p != 0 and sigma(1093,4) % p != 0,
            'non-emitting alternative rows not verified')
    s10 = sigma(3,10)
    require(gcd(s10,prod(ban)) == 1 and all(s10 % q for q in (1093, 797161, p)),
            'a lower v3 bound plus common bans must not trigger either exact root emission')
    require(5 % 4 == 1 and gcd(sigma(5,1),prod(ban)) == 1 and gcd(sigma(797161,1),prod(ban)) == 1,
            'common bans alone do not fix the Euler owner')
    require(p-1 == 2**2*3*5*7*13*73 and 3**p > BOUND, 'pivot group order or index cap mismatch')
    require(pow(3,26,p) == 1 and pow(3,13,p) != 1 and pow(3,2,p) != 1,
            'order of 3 at pivot should be even')
    require(1093 % p != 1 and pow(1093,3,p) == 1 and vp(1093**3-1,p) == 1,
            'order and first lift of 1093 at pivot mismatch')
    require(797161 % p == p-1 and vp(797161+1,p) == 1, 'order and first lift of 797161 mismatch')
    records = {}
    for h, branch in ((102,'A'),(108,'B')):
        require(prime_small(h+1) and h+1 != p and p % (h+1) != 1,
                'cyclotomic order or ramified prime mismatch')
        s = sigma(p,h)
        require(s % (h+1) != 0, 'unstripped ramified prime')
        require(s % 2 == 1 and gcd(s, p*prod(ban)*3*1093*797161) == 1 and isqrt(s)**2 < s,
                'common residual block arithmetic mismatch')
        guard_size = 3**6*p**h*s
        require(guard_size <= BOUND, 'unexpected guard-only mass exclusion')
        b = {}
        for e, tag, aux in ((6,f'B2-{h}',(1093,2)),(12,branch,(797161,1))):
            rows = tuple(map(tuple, scoped[e]['branches'][tag]['rows']))
            require(rows == ((3,e),aux,(p,h)) and pivot_matches(dict(rows),dict(rows),ban,h),
                    'wrong source prefix or missing common pivot guard')
            x = prod(q**a for q,a in rows)
            odd = prod(sigma(q,a) for q,a in rows) // (2 if e == 12 else 1)
            d = odd
            for q, _ in rows:
                d //= q**vp(d,q)
            require(d == s, 'full exact residual differs from common block')
            b[tag] = dict(demands={q: a-vp(odd,q) for q,a in rows},
                          exact_mass_digits=len(str(x)), euler_fixed=e == 12)
        records[h] = dict(block_digits=len(str(s)), block_mod_8=s%8,
                          block_sha256=sha256(str(s).encode('ascii')).hexdigest(),
                          common_divisor_digits=len(str(guard_size)), prefixes=b)
    return dict(common_bans=ban, exact_pivot=p, records=records)


def rejects(call, expected):
    try:
        call()
    except ValueError as ex:
        require(expected in str(ex), 'wrong rejection: '+str(ex))
    else:
        raise ValueError('negative control passed')


def tests(guards):
    sample = read(HERE/'Guards.json')['records'][0]
    rejects(lambda: check_guard(dict(sample, fraction='66531987/31018364')), 'incorrect claimed witness')
    rejects(lambda: check_guard(dict(sample, id='0'*64)), 'incorrect semantic ID')
    rejects(lambda: check_guard(dict(sample, euler=5)), 'unsupported or missing')
    rejects(lambda: check_guard(dict(sample, E_eq=[[19,2]])), 'lower bounds')
    rejects(lambda: check_guard(dict(sample, F_ban=[11])), 'lower bounds')
    rejects(lambda: check_guard(dict(sample, E_ge=[[3,2],[3,2],[5,1],[7,2]])), 'duplicate')
    rejects(lambda: check_guard(dict(sample, E_ge=[[3,2],[5,1],[9,2]])), 'invalid valuation')
    rejects(lambda: check_guard(dict(sample, E_ge=[[3,2],[5,True]])), 'invalid valuation')
    rejects(lambda: check_guard(dict(sample, E_ge=[[3,2],[5,1]])), 'strict excess')
    rows = guards[0][0]
    for p, e in rows:
        weakened = dict(rows)
        weakened[p] = e-1
        require(not implies(weakened, rows), 'missing lower bound matched')
    require(implies(dict(rows) | {19:32}, rows), 'a stronger exact root must match')
    require(not any(implies(dict(BASE), r) for r,_ in guards), 'root premises alone matched')
    require(not any(implies(dict(BASE) | {p:ordinary_floor(p) for p in s}, r)
                    for s in ((5,), (7,), (11,13), (11,17)) for r,_ in guards),
            'missing support matched')
    require(Fraction(66531987,31018364) != factors(rows), 'report literal unexpectedly correct')
    require(all(value > Fraction(9,4) for _,value in guards[3:]), 'strict quarter margins fail')
    # A lower-bound row supplies no exact sigma or capacity (e.g. sigma(19^4)
    # need not include Phi_3(19), even though 19^2 divides 19^4).
    require(sigma(19,4) % (3*127) != 0, 'exact-sigma leakage control failed')
    p, h, b = 398581, 102, {7,11,13,19,31}
    require(sigma(p,h) != sigma(p,108), 'different pivot heights collapsed')
    require(not pivot_matches({3:6,p:102}, {}, b, h) and
            not pivot_matches({3:6,p:108}, {p:108}, b, h) and
            not pivot_matches({3:6,p:102}, {p:102}, b-{11}, h) and
            not pivot_matches({3:4,p:102}, {p:102}, b, h),
            'guard leaked an exact height, ban, or minimum valuation')


def projections(keys, guards):
    # Exactly 2^8 truth assignments to the eight support variables appearing in
    # the disclosed examples, per ledger key. Not observed search states.
    support = sorted(set().union(*map(set,SUPPORTS)))
    counts = [0]*len(guards)
    union = comparable = 0
    for _,e in keys:
        for bits in product((0,1), repeat=len(support)):
            lo = dict(BASE) | {19:e} | {p:ordinary_floor(p) for p,b in zip(support,bits) if b}
            hits = [implies(lo,r) for r,_ in guards]
            for i,b in enumerate(hits):
                counts[i] += b
            union += any(hits)
            comparable += factors(lo.items()) > 2
    return dict(assignments=len(keys)*2**len(support), per_guard=counts,
                guard_union=union, direct_lower_bound_positive=comparable)


def main():
    guards = load_guards()
    keys, emissions = family()
    tests(guards)
    receipt = json.dumps(dict(keys=keys, emissions=emissions, baseline=str(factors(BASE)),
                              examples=[str(v) for _,v in guards], pivots=pivots(),
                              generated_projections=projections(keys, guards)), indent=2)
    require(json.loads(receipt) == read(HERE/'ArithmeticReceipt.json'), 'arithmetic receipt mismatch')
    print(receipt)


if __name__ == '__main__':
    main()
