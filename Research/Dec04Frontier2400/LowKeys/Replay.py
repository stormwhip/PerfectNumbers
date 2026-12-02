"""Replay exact first-fiber evidence, with historical (7,18) residual pinned.

Run with python -I -S -B -X int_max_str_digits=0 on this file.
"""
import argparse
from functools import cache
from hashlib import sha256
import json
from math import gcd, isqrt, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(HERE), str(R / 'ProofTreeV22')]
from BigPrime import load_registry
import Verify
from Prepare import Q19, Q7, OPEN7, domain
from VerifyFibers import C, B, verify, exact_leaf


def frozen(path, sha, *, text=False):
    raw = (R / path).read_bytes()
    if text:
        raw = raw.replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == sha, path
    return raw


def verify_7_history():
    low = 'FinalNight2400/LowSeven/Low18.json.gz'
    frozen(low, 'b68b20069c0c73143109afefcd4e54e999fbe24933d26e5f0963587cfdaeb7e0')
    report = verify(R / low)
    whole, tail = domain(7, Q7)
    assert (report['key'], report['pivot'], report['domain'], report['first_out_of_size']) == ([7, 18], str(Q7), whole, tail)
    assert len(report['covered']) == 30 and len(whole) == 44 and tail == 189

    raw = frozen('FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json',
                 '64e2ac5961f443b8d47145ac5147c56b1f7126a0a14e735360db0ee8afbacb8e')
    d = json.loads(raw)
    assert d['h'] == 8 and 8 in report['open'] and d['above_B'] is True
    @cache
    def prime(q):
        u = q
        if q >= 2**64:
            for row in d['ecpp'][str(q)]:
                assert row[0] == u
                u = C.pc.level(*row)
        assert C.pc.prime64(u)
        return True
    prefix = [(7,18), (Q7,8)]
    state = C.State(prefix)
    k = list(map(int, d['roots']))
    o = [tuple(map(int, ab)) for ab in d['owners']]
    h = d['head']
    C.validate_forest(state, k, o, h, prime)
    a = C.Forest(state, k, o, h).lower()[0]
    b = exact_leaf(prefix, k, o, h)
    assert a > B and b > B and a.bit_length() == b.bit_length() == 8103

    base = 'GeminiFrontier/November28/'
    script = frozen(base + 'Submitted.py', '8ba69b99be28e0ef11968dac1afc24e5e187b432b4298c0c035dba09be7daa99', text=True)
    certs = json.loads(frozen(base + 'Certificates.json', 'ef8ade9bd3fbce68c80ccc66f33041cc32313f7dd29810529a9201ce5f055bc8', text=True))
    env = {'__name__': '_low_key_history', '__file__': str(R / base / 'Submitted.py')}
    exec(compile(script, env['__file__'], 'exec'), env)
    (proof,) = [p for p in certs['Proofs'] if p['Key'] == [7,18]]
    assert proof['ProofID'] == 'G_h66' and proof['CanonicalBans'] == [19]
    assert [(int(q), e) for q, e in proof['ExactPrefix']] == [(7,18), (Q7,66)]
    assert proof['Method'] == 'single_target_pricing_open_euler_qr_outer'
    primes = env['verify_pratt_certificates'](certs['CertifiedPrimes'])
    assert int(proof['Parameters']['primitive_root']) == primes[Q7]['g']
    r = env['verify_single_target_open_euler_qr_outer'](proof, primes)
    assert r.startswith('CLOSED') and 66 in report['open']
    residual = sorted(set(report['open']) - {8, 66})
    assert residual == list(OPEN7)
    return whole, residual, env, primes


def window58(env, primes, registry):
    # Same square-atom price and reciprocity as the frozen G_h66 proof.
    # This is an explicit window restriction, not a first-fiber exclusion.
    f = 58
    x = 7**18 * Q7**f
    a0 = C.sigma(Q7, f)
    d = 419 * a0
    assert Q7 % 4 == 3 and gcd(419, a0) == 1 and 2*Q7 - 1 > 419
    assert not C.State([(7,18),(Q7,f)]).conflict
    assert C.State([(7,18),(Q7,f)]).D == d
    assert primes[Q7]['factors'] == {2: 1, 13: 1, 19: 1, 15913: 1, 576791: 1}
    u, exceptions = env['compute_single_target_deficit_exact'](
        Q7, primes[Q7]['g'], 12, f-1, primes[Q7]['factors'], {7,Q7}, {19}, False)
    assert len(exceptions) == 1
    satellite = 1657512883366138664291
    assert registry(satellite) and C.pc.prime64(419)
    assert a0 % satellite == 0 and a0 % satellite**2 != 0
    residual = a0 // satellite
    assert len(str(residual)) == 713
    assert pow(2, residual-1, residual) != 1  # compositeness, not squarefreeness
    assert isqrt(residual)**2 != residual
    assert a0 % 59 != 0  # every prime divisor of Phi_59(t) has order 59
    assert C.pc.prime64(59) and a0 % 2 == 1
    # Direct odd-perfect-partition-safe roughness certificate for the large
    # cofactor: the only possible prime candidates are 1 mod 118. Testing
    # all progression values (primality unnecessary) gives strict roughness.
    rough = 10**7
    tested = (rough-1)//118
    assert all(residual % (118*k+1) != 0 for k in range(1,tested+1))
    alive = []
    source_floors = {}
    for i in range(f):
        m = Q7**i
        a = max(5, 2*m-1)
        if x * a * Q7**(12*(f-1-i)) * u.denominator > B * u.numerator:
            continue
        # Reciprocity excludes internal Euler for i >= 1. Thus X*D*q^alpha
        # divides N, and alpha>=5 is impossible for every surviving window.
        assert i >= 1 and x*d*a**5 > B
        if x*d*a <= B:
            alive.append(i)
            # If r^g supplies q, then q < (3/2) r^g and N is a multiple
            # of X*D*q*r^g/gcd(D,r^g). The two fixed rows cannot supply q.
            # Hence the supplier has mandatory overlap gcd(D,r^g) > threshold.
            n, den = 2*x*d*a*a, 3*B
            k = (n//den).bit_length()
            from PivotCheck import floor10
            floor = floor10(n//den)
            assert n > den * 10**floor and k > 1
            # v_r(D)=1 would leave an unpaid factor r since g>=2.
            # The required r > 10**floor is already too expensive.
            assert x*d*a*10**floor > B
            # Every possible r is therefore in the residual (both known
            # prime factors occur only once), with r**2 dividing it. Its
            # prime-power overlap uses more than half the residual's log mass.
            assert 10**(2*floor) > residual
            source_floors[i] = floor
    assert alive == list(range(51,58))
    assert list(source_floors.values()) == [377, 402, 428, 453, 478, 503, 529]
    print(json.dumps({'key': [7,18], 'f': 58, 'proved': False,
                      'necessary_euler_exponent': 1, 'open_euler_returns': alive,
                      'supplier_overlap_strict_floor10': source_floors,
                      'supplier_requires_square_divisor_of_residual': True,
                      'residual_composite_digits': len(str(residual)),
                      'residual_prime_factor_strict_lower_bound': rough,
                      'progression_values_tested': tested}), flush=True)


def seed(p, q, f):
    return f'V22SEED1\nbound 2400\nexact {p} 18\nexact {q} {f}\n' + ('ban 19\n' if p == 7 else '')


def independent_domain(p, q):
    # Standalone integer accounting, deliberately not using Compose.State.
    bad = () if p == 19 else (19,)
    B0 = 10**2400
    calc = lambda z, h: (z**(h+1)-1)//(z-1)
    A = calc(p, 18)
    assert A % q == 0 and A % q**2 != 0
    assert (A == q if p == 19 else A == 419*q)
    out, f = [], 1
    while p**18 * (A//q) * q**f <= B0:
        if f % 2 == 0 or q % 4 == f % 4 == 1:
            X = p**18 * q**f
            S = A * calc(q, f)
            odd = S // (1 + f%2)
            if (S <= 2*X and gcd(odd, prod(bad)) == 1 and odd % p**19 != 0 and
                odd % q**(f+1) != 0 and X * (odd//gcd(X, odd)) <= B0):
                out.append(f)
        f += 1
    return out, f


def main():
    assert __debug__, 'assertions are required'
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--open-queries', action='store_true', help='also print exact scopes of unclosed V22 leaves')
    args = cli.parse_args()
    registry = load_registry(HERE / 'Registry.json')
    assert registry(Q19) and C.pc.prime64(Q7)
    whole7, open7, env, primes = verify_7_history()
    window58(env, primes, registry)
    domains = {19: domain(19, Q19), 7: (whole7, 189)}
    assert domains[19] == independent_domain(19, Q19)
    assert domains[7] == independent_domain(7, Q7)
    print(json.dumps({'historical_7x18': sorted(set(whole7)-set(open7)), 'open_before_7x18': open7}), flush=True)
    expected = {19: [14,21,29,32,34,41,44,45,46,48,49,50], 7: []}
    closed = {19: [], 7: []}
    partial = set()
    for cert in sorted((HERE / 'Certificates').glob('*.v22')):
        name = cert.name.split('.')
        p, f = map(int, name[0][1:].split('f'))
        assert p in (7, 19) and f in domains[p][0]
        assert len(name) == 2 or name[1:] == ['partial', 'v22'], cert
        assert p != 7 or f in open7
        q = Q19 if p == 19 else Q7
        result = Verify.verify_summary(seed(p, q, f), cert.read_text(encoding='ascii'),
                                       registry=registry, collect_open=args.open_queries)
        assert result.proved == (len(name) == 2), cert
        if result.proved:
            closed[p].append(f)
        else:
            partial.add((p, f))
            assert (p, f, result.closed_leaves, result.open_leaves) == (7, 58, 16453, 667)
        record = {'key': [p,18], 'f': f, 'proved': result.proved,
                  'closed_leaves': result.closed_leaves, 'open_leaves': result.open_leaves,
                  'operators': result.operators}
        if args.open_queries:
            record['open_queries'] = [
                {'exact': s.exact, 'present': sorted(s.present), 'ban': sorted(s.ban)}
                for s in result.open_queries]
        print(json.dumps(record), flush=True)
    assert {p:sorted(v) for p,v in closed.items()} == expected and partial == {(7,58)}
    for p in (19, 7):
        d, t = domains[p]
        assert len(d) == (38 if p == 19 else 44)
        a = d if p == 19 else open7
        print(json.dumps({'key': [p, 18], 'domain': d, 'strict_tail': t,
                          'new': sorted(closed[p]), 'open': sorted(set(a)-set(closed[p]))}), flush=True)


if __name__ == '__main__':
    main()
