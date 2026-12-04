"""Directed row rebates for the canonical (3,12):B ordered support partition."""
from collections import defaultdict
from functools import cache
from pathlib import Path
import sys

V22 = Path(__file__).resolve().parents[2] / 'ProofTreeV22'
sys.path.insert(0, str(V22))
from RoadB import verify_partition
from RoadBChildren import P, CAP_PRIME, HORIZON, GAP, WANT, _menu
from Verify import (JOINT_DEN as DEN, LN2, _arithmetic, _floor_log, _joint_logs,
                    _local_checker, _log_bounds, _prime, _sieve, _vp)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def run(cut=1000, explicit_limit=48, factor_limit=25000, *, small_receivers=False,
        exact_abundance_limit=6, receiver_upgrade=False, second_edge=False):
    require(__debug__, 'assertions required by imported replay')
    B, states, qs, _ = verify_partition()
    root = states[0]
    ar = _arithmetic(root)
    base, tail = _menu(B, root, ar, qs)
    cap, head = B // ar.x, B // (ar.x * ar.d)
    need = _log_bounds(2 * ar.x, ar.sigma)[0]
    budget = _log_bounds(cap, P**(2 * GAP))[1]
    up = _log_bounds(P, 1)[1]
    minimum_mu = (DEN * _joint_logs(HORIZON + 1)[1] + LN2[0] - 1) // LN2[0]
    lte = _local_checker('LTESupply')
    zero = root.ban | {CAP_PRIME}
    orders = {q: lte._orders(q - 1) for q in set(qs) | zero | {P}}
    rows = {}
    require(not root.present - set(qs) and root.euler, 'unexpected root')
    for q, (abund, classes) in base.items():
        if q > cut:
            rows[q] = [(v, k, c, abund, 0) for (v, k), c in classes.items()]
            continue
        top = min(_floor_log(cap, q), _vp(ar.d, q)[0] + _floor_log(head, q))

        def ord_for(z):
            return z if q % z == 1 else next((o for o in orders[z] if o > 1 and o % 2 and pow(q, o, z) == 1), 2)

        blocked = [ord_for(z) for z in zero]
        extra = [ord_for(z) for z in qs]
        d = ord_for(P)
        v, m = 0, P
        if d <= top + 1 and d % 2:
            while v <= GAP and pow(q, d, m) == 1:
                v += 1
                m *= P
        lq = _joint_logs(q)[0]
        explicit, compressed = [], {}
        for a in range(2, top + 1, 2):
            n = a + 1
            if any(n % z == 0 for z in blocked):
                continue
            j = v if n % d == 0 else 0
            s = _vp(n, 3)[0] if q % 3 == 1 else 0
            if j > GAP or s > WANT:
                continue
            k = next((i for i, d0 in enumerate(extra) if n % d0 == 0), len(extra))
            cost = a * lq - 2 * j * up
            if a < explicit_limit:
                x = q**a
                upper = _log_bounds(q * x - 1, (q - 1) * x)[1] if a <= exact_abundance_limit else abund
                explicit.append((s, k, cost, upper, a))
            else:
                compressed[s, k] = min(compressed.get((s, k), cost), cost)
        rows[q] = explicit + [(s, k, c, abund, 0) for (s, k), c in compressed.items()]

    trial = _sieve(factor_limit)

    @cache
    def factors(q, a):
        n = (q**(a + 1) - 1) // (q - 1)
        result = {}
        for f in trial:
            if f * f > n:
                break
            if n % f == 0:
                result[f], n = _vp(n, f)
        if n > 1 and n < 2**64 and _prime(n):
            result[n] = 1
        return result

    @cache
    def receiver(f):
        if (f <= cut and not small_receivers) or f in (3, P, CAP_PRIME) or f in tail:
            return None
        require(_prime(f) and _floor_log(cap, 5) + 1 < P, 'receiver scope')
        top = _floor_log(cap, f) + 1
        if f % P != 1 and any(d > 1 and d % 2 and d <= top and pow(f, d, P) == 1 for d in orders[P]):
            return None
        return _joint_logs(f)

    @cache
    def options_for(i, mu, eta, report=False):
        q0, st = qs[i], states[i]
        require(st.exact == root.exact and st.present == {q0} and st.ban == root.ban | set(qs[:i]), 'child scope')
        require(mu >= minimum_mu and eta <= 0, 'unsafe signed tail weights')
        options, targets = {}, defaultdict(set)
        for q, choices in rows.items():
            if q in st.ban:
                continue
            keep = []
            for v, k, c, u, a in choices:
                if k < i:
                    continue
                w = DEN * (u + eta * v) - mu * c
                if w <= 0 and q != q0:
                    continue
                fs = {f: n for f, n in factors(q, a).items()
                      if f != q0 and f not in st.ban and receiver(f) is not None} if a else {}
                keep.append((w, fs))
            if keep:
                options[q] = keep
        require(q0 in options, 'missing mandatory row')
        for q, choices in options.items():
            for _, fs in choices:
                for f in tuple(fs):
                    lo, hi = receiver(f)
                    if f in options or 2 * mu * lo <= DEN * hi:
                        del fs[f]
                    else:
                        targets[f].add(q)
        @cache
        def admissible(f, n):
            a = n + n % 2
            for _ in range(20):
                s = (f**(a+1)-1)//(f-1)
                if all(s % z for z in st.ban | {CAP_PRIME}):
                    return a, True
                a += 2
            return a, False

        upgrades, used = {}, set()
        if second_edge:
            require(receiver_upgrade, 'second edge requires upgraded first edge')
            for f, senders in sorted(targets.items()):
                if len(senders) != 1:
                    continue
                sender, = senders
                counts = {fs[f] for _, fs in options[sender] if f in fs}
                lo, _ = receiver(f)
                possible = {}
                for n in counts:
                    a, legal = admissible(f, n)
                    if not legal or a > 10:
                        continue
                    for g, v in factors(f, a).items():
                        if g in used or g in targets or g in options or g in st.ban or receiver(g) is None:
                            continue
                        lg, ug = receiver(g)
                        rebate = min(2 * mu * lo, (v + v % 2) * mu * lg - DEN * ug)
                        if rebate > 0:
                            possible[n, g] = rebate
                if possible:
                    # Reserve one grandchild base globally for each selected
                    # unique first receiver, independent of the actual row.
                    g = max({g for _, g in possible}, key=lambda g: (sum(possible.get((n,g),0) for n in counts), -g))
                    for n in counts:
                        upgrades[f,n] = possible.get((n,g), 0)
                    used.add(g)

        price = {}
        for f, senders in targets.items():
            lo, hi = receiver(f)
            require(f not in options and f not in st.ban and f not in dict(st.exact) and 2 * mu * lo > DEN * hi,
                    'receiver counted elsewhere or not negative')
            if len(senders) == 1:
                def unique(n, f=f, lo=lo, hi=hi):
                    # The affordable exponent is at least the first even
                    # height not excluded by a banned or saturated output.
                    a = admissible(f,n)[0] if receiver_upgrade else n + n % 2
                    return a * mu * lo - DEN * hi + upgrades.get((f,n), 0)
                price[f] = unique
            else:
                price[f] = lambda n, lo=lo, hi=hi: n * (mu * lo - (DEN * hi + 1) // 2)
        score = DEN * (need + eta * WANT) - mu * budget
        scored = {} if report else None
        for q, choices in options.items():
            best = max(w - sum(price[f](n) for f, n in fs.items()) for w, fs in choices)
            score -= best if q == q0 else max(0, best)
            if report:
                scored[q] = best
        return (score, scored) if report else score

    require(len(set(qs)) == len(qs) and len(states) == len(qs), 'invalid ordered cover')
    return qs, minimum_mu, options_for


# Directed integer margins, with coefficients chosen in discovery only.
WITNESSES = {53: (1850, 0, 137_549_024_415_963_190),
             59: (1600, -250_000_000, 27_891_946_763_998_592),
             61: (1600, -400_000_000, 142_836_472_217_157_376),
             67: (1420, -800_000_000, 85_552_447_920_878_336),
             71: (1420, -800_000_000, 302_022_183_773_038_760)}


def verify():
    from RoadBChildren import verify_children
    closed, residual, _ = verify_children()
    qs, _, evaluate = run()
    uq, _, upgraded = run(small_receivers=True, exact_abundance_limit=10, receiver_upgrade=True)
    wq, _, wide = run(cut=2000, explicit_limit=64, factor_limit=60000, small_receivers=True,
                      exact_abundance_limit=10, receiver_upgrade=True)
    tq, _, two = run(cut=2000, explicit_limit=64, factor_limit=60000, small_receivers=True,
                     exact_abundance_limit=10, receiver_upgrade=True, second_edge=True)
    require(qs == uq == wq == tq and set(WITNESSES) <= set(residual), 'witness overlaps previously closed children')
    for q, (mu, eta, expected) in WITNESSES.items():
        fn = {53: two, 59: wide, 61: upgraded}.get(q, evaluate)
        margin = fn(qs.index(q), mu, eta)
        require(margin == expected and margin > 0, 'nonpositive or changed directed margin')
        print(f'PROVED (3,12):B full ordered child {q}, directed margin {margin}')
    remaining = sorted(set(residual) - set(WITNESSES))
    require(len(closed) + len(WITNESSES) + len(remaining) == len(qs), 'incomplete partition accounting')
    print(f'OPEN (3,12):B, leaves remaining {remaining}; 0 keys or shards claimed')


if __name__ == '__main__':
    verify()
