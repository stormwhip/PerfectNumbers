"""Standard-library LP replay for Round 3 B-tail certificates.

Model adapted from local research-lp-312-b47 commit 5b9e2a30,
Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/LP/VerifyLP.py.
"""
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from math import gcd

from BtailCensus import census, verify_partition, P, CAP_PRIME, HORIZON, GAP, WANT
from Verify import (LOG_SCALE as S, _arithmetic, _floor_log, _joint_logs,
                    _local_checker, _log_bounds, _prime, _sieve, _vp, _split)


def sigma(q, a):
    return (q**(a+1)-1)//(q-1)


@cache
def premises(q0):
    B, states, qs, margin = verify_partition()
    i = qs.index(q0)
    root, child = states[0], states[i]
    ar = _arithmetic(child)
    assert B == 10**2400 and margin == 70296021225193080
    assert child.exact == ((3, 12), (P, 108), (CAP_PRIME, 1)) and child.euler
    assert child.present == {q0} and child.ban == root.ban | set(qs[:i])
    assert not ar.conflict and ar == _arithmetic(root)
    assert _prime(CAP_PRIME) and CAP_PRIME % 4 == 1
    assert sigma(3, 12) == CAP_PRIME and sigma(CAP_PRIME, 1) == 2*P
    assert WANT == 12 - _vp(ar.sigma, 3)[0] and GAP == 108 - _vp(ar.sigma, P)[0]
    assert _vp(ar.sigma, CAP_PRIME)[0] == 1
    return B, child, ar


@cache
def partial(q, a):
    n = sigma(q, a)
    out = {}
    for p in _sieve(6000):
        if p*p > n:
            break
        if n % p == 0:
            out[p], n = _vp(n, p)
    if 1 < n < 2**64 and _prime(n):
        out[n] = 1
    return out


def signed_log(n, d):
    return _log_bounds(n, d)[0] if n >= d else -_log_bounds(d, n)[1]


@dataclass
class Model:
    names: list
    rows: dict
    first: dict
    groups: dict


@cache
def height_menu(q0):
    B, child, ar = premises(q0)
    cap, head = B//ar.x, B//(ar.x*ar.d)
    zero = child.ban | {CAP_PRIME}
    lte = _local_checker('LTESupply')
    orders = {p: lte._orders(p-1) for p in zero | {P}}

    def order(q, p):
        if q % p == 1:
            return p
        return next((d for d in orders[p] if d > 1 and d % 2 and pow(q, d, p) == 1), 2)

    @cache
    def menu(q):
        top = min(_floor_log(cap, q), _vp(ar.d, q)[0] + _floor_log(head, q))
        d = order(q, P)
        blocks = [order(q, p) for p in sorted(zero)]
        dep, m = 0, P
        if d % 2 and d <= top+1:
            while dep <= GAP and pow(q, d, m) == 1:
                dep += 1
                m *= P
        return tuple((e, j, v) for e in range(2, top+1, 2)
                     if not any((e+1) % b == 0 for b in blocks)
                     and (j := (dep if (e+1) % d == 0 else 0)) <= GAP
                     and (v := (_vp(e+1, 3)[0] if q % 3 == 1 else 0)) <= WANT)
    return menu


@cache
def row_logs(q, e):
    lo, hi = _joint_logs(q)
    return lo, (_log_bounds(sigma(q,e), q**e)[1] if e <= 10 else hi)


def build(a, q0, factors, *, policy, proof_primes, extra):
    B, child, ar = premises(q0)
    k, num, den = policy
    assert k >= 2 and q0 in (41, 43)
    _, exceptions = census(k, num, den, q0)
    retained = {p for p, *_ in exceptions}
    sq = sigma(q0, a)
    cap, head = B//ar.x, B//(ar.x*ar.d)
    assert a >= 2 and a % 2 == 0 and ar.d % q0 and q0**a <= head
    zero = child.ban | {CAP_PRIME}
    fixed = zero | {3, P, q0}
    assert all(sq % p for p in zero)
    j0, v3 = _vp(sq, P)[0], _vp(sq, 3)[0]
    assert j0 <= GAP and v3 <= WANT
    rem, first = sq, {}
    for p in factors:
        assert p not in fixed and p not in first and proof_primes(p)
        first[p], rem = _vp(rem, p)
        assert first[p] > 0

    # The complete finite set is all unbanned primes through HORIZON,
    # the exceptional Hensel bases, and certified receivers of selected edges.
    ordinary = set(_sieve(HORIZON)) - fixed
    menu = height_menu(q0)
    assert all((e, j, v) in menu(q) for q, e, j, v in exceptions
               if q**e <= cap and q**max(0,e-_vp(ar.d,q)[0]) <= head)

    assert _floor_log(cap, 5)+1 < P
    # Reuse the two-hop valuation mechanism. Beyond these senders/heights no
    # output is asserted. Explicit second receivers from verified edges
    # are modeled even above the Hensel horizon, never as a second charge.
    edges = {}
    targets = set(first)
    for q in sorted({p for p in ordinary if p <= 600} | first.keys() | retained):
        for e, _, _ in menu(q):
            if e > 10:
                break
            verified = dict(partial(q, e))
            for p in (extra or {}).get((q,e), ()):
                assert proof_primes(p) and sigma(q, e) % p == 0
                verified[p] = _vp(sigma(q, e), p)[0]
            f = {p: k for p, k in verified.items() if p not in fixed}
            if q0 in verified:
                f[q0] = verified[q0]
            if f:
                edges[q, e] = f
                targets.update(f.keys() - {q0})

    names, rows, groups = [], {}, {}

    def col(name):
        names.append(name)
        return len(names)-1

    def row(name, rhs, scale=1):
        assert name not in rows
        coeff = {}
        rows[name] = (coeff, rhs, scale)
        return coeff

    # All rows are <=. Last field is only a discovery normalization.
    budget = row('volume', _log_bounds(cap, P**(2*GAP))[1] - a*_joint_logs(q0)[0] + 2*j0*_log_bounds(P, 1)[1], S)
    abund = row('abundance', -_log_bounds(2*ar.x, ar.sigma)[0]
                + _log_bounds(sq, q0**a)[1], S)
    pp = row('P+', GAP-j0)
    pm = row('P-', j0-GAP)
    vp = row('3+', WANT-v3)
    vm = row('3-', v3-WANT)

    # An unresolved row outside the exact census costs at least ln(K),
    # and at least j*ln(num/den).  One shared aggregate adjusted log cost.
    lk, lr = _log_bounds(k, 1)[0], _log_bounds(num, den)[0]
    floor = max(lr, lk//GAP)
    t, tp, tv = map(col, ('tail.log', 'tail.P', 'tail.3'))
    budget[t] = S
    abund[t] = -((S*_joint_logs(HORIZON+1)[1]+lk-1)//lk)
    pp[tp], pm[tp], vp[tv], vm[tv] = 1, -1, 1, -1
    row('tail.P', 0, S).update({tp: floor, t: -S})
    row('tail.3', 0, S).update({tv: lk, t: -WANT*S})

    recv, threshold = {}, {}
    gates = defaultdict(set)
    for p, k in first.items():
        gates[p].add(k+_vp(ar.d, p)[0])
    for fs in edges.values():
        for p, k in fs.items():
            if p != q0:
                gates[p].add(k+_vp(ar.d, p)[0])
    for p in sorted(targets | {q0}):
        v0 = _vp(ar.d, p)[0] + first.get(p, 0)
        recv[p] = row(f'recv:{p}', a-v0 if p == q0 else -v0)
        for k in sorted(gates[p]):
            if p != q0:
                threshold[p,k] = row(f'gate:{p}:{k}', -int(p in first and v0 >= k))

    up = _log_bounds(P, 1)[1]
    for q in sorted(ordinary | retained | targets):
        gname = f'group:{q}'
        group = row(gname, 1)
        groups[gname] = group
        lo, hi = _joint_logs(q)
        v0 = _vp(ar.d, q)[0] + first.get(q, 0)
        records = {}
        for e, j, v in menu(q):
            if e < v0:
                continue
            fs = edges.get((q,e), {})
            # At a receiver, retain each height so every gate and the
            # aggregate incoming valuation use the same row variable.
            height = e if q in targets else 0
            _, u = row_logs(q, e)
            c = e*lo - 2*j*up if q <= HORIZON or not j else signed_log(q**e, P**(2*j))
            key = (height, j, v, tuple(sorted(fs.items())))
            if key in records:
                old_c, old_u = records[key]
                c, u = min(old_c, c), max(old_u, u)
            records[key] = c, u
        for (height,j,v,fs),(c,u) in sorted(records.items()):
            i = col((q, height, j, v, fs))
            group[i], budget[i], abund[i] = 1, c, -u
            if j:
                pp[i], pm[i] = j, -j
            if v:
                vp[i], vm[i] = v, -v
            if height:
                recv[q][i] = -height
                for k in gates[q]:
                    if height >= k:
                        threshold[q,k][i] = -1
            for p,k in fs:
                assert p != q
                recv[p][i] = k
                if p != q0:
                    # Per-sender activation: sum over its mutually exclusive
                    # heights cannot exceed receiver activation at the gate.
                    k += _vp(ar.d, p)[0]
                    name = f'edge:{q}:{p}:{k}'
                    if name not in rows:
                        row(name, 0).update(threshold[p,k])
                    rows[name][0][i] = 1
    # Before relaxing base choices to fractions, cap the integral total
    # explicit P-supply by one height per base. If short, at least one
    # anonymous row exists and pays the entire threshold ln(K).
    max_explicit = sum(max((names[i][2] for i in group), default=0) for group in groups.values())
    if max_explicit < GAP - j0:
        row('tail.present', -lk, S)[t] = -S
    # A gate at fixed incoming demand requires the receiver even if no
    # optional sender fires. Empty RHS-zero gates would add nothing.
    for (p,k) in list(threshold):
        name = f'gate:{p}:{k}'
        if rows[name][1] == 0:
            del rows[name]
    # Gate rows were populated in q order; merge completed receiver sides.
    for name, (coeff, _, _) in rows.items():
        if name.startswith('edge:'):
            _, _, p, k = name.split(':')
            coeff.update(threshold[int(p),int(k)])
    return Model(names, rows, first, groups)


def verify(model, multipliers):
    assert isinstance(multipliers, dict) and multipliers
    combined = [0]*len(model.names)
    rhs = 0
    for name, weight in multipliers.items():
        assert type(weight) is int and weight > 0
        coeff, b, _ = model.rows[name]
        for i, x in coeff.items():
            combined[i] += weight*x
        rhs += weight*b
    assert min(combined) >= 0, (min(combined), model.names[combined.index(min(combined))])
    assert rhs < 0, rhs
    return -rhs



def domain(q):
    B, child, ar = premises(q)
    full = [dict(s.exact)[q] for s in _split(child, ar, q, B)]
    legal = set()
    for a in full:
        n = sigma(q, a)
        if (all(n % p for p in child.ban | {CAP_PRIME})
                and _vp(n, P)[0] <= GAP and _vp(n, 3)[0] <= WANT):
            legal.add(a)
    return full, legal


def model(q, a, policy, proof):
    chain = {int(n): items for n, items in proof['pock'].items()}

    @cache
    def checked(n):
        if n < 2**64:
            return _prime(n)
        f = 1
        assert chain[n] and len({p for p, _ in chain[n]}) == len(chain[n])
        for p,b in chain[n]:
            assert 1 < p < n and 1 < b < n and (n-1) % p == 0 and checked(p)
            assert pow(b,n-1,n) == 1 and gcd(pow(b,(n-1)//p,n)-1,n) == 1
            f *= p
        assert f*f > n
        return True

    extra = {tuple(map(int, key.split(':'))): vals for key, vals in proof['extra'].items()}
    return build(a, q, proof['factors'], policy=policy, proof_primes=checked, extra=extra)
