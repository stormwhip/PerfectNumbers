"""Cold, standard-library audit of the exact h40 / 854308671269^13 prefix."""
import json
from math import gcd, isqrt, prod
from pathlib import Path

P = 854308671269
T = (19**31 - 1) // 18
S = 130027
BOUND = 10**2400
KEY = [19, 30]
SCOPE = [12, 40, P, 13]
ROWS = ((19, 30), (T, 12), (S, 40), (P, 13))
HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / 'P19I00009'


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def trial_prime(n):
    return n == 2 or (n > 2 and n % 2 == 1 and
                      all(n % d for d in range(3, isqrt(n) + 1, 2)))


def sigma(p, e):
    return (p**(e + 1) - 1) // (p - 1)


def valuation(n, p):
    out = 0
    while n % p == 0:
        n //= p
        out += 1
    return out


def state(rows):
    x = prod(p**e for p, e in rows)
    y = prod(sigma(p, e) for p, e in rows)
    odd = y // (y & -y)
    return x, y, odd // gcd(x, odd)


def authenticate():
    # Full Lucas certificate for T, with elementary checks on every factor.
    tf = {2: 2, 3: 1, 5: 2, 7: 3, 11: 1, 19: 1, 31: 1, 61: 1,
          127: 1, 151: 1, 211: 1, 271: 1, 911: 1, 2251: 1, 1081291: 1, 2460181: 1}
    require(prod(q**e for q, e in tf.items()) == T - 1 and all(map(trial_prime, tf)),
            'invalid factorization of T - 1')
    require(pow(6, T - 1, T) == 1 and
            all(gcd(pow(6, (T - 1)//q, T) - 1, T) == 1 for q in tf), 'T Lucas witness failed')
    require(all(map(trial_prime, (19, S, P))), 'a fixed base is composite')
    require(sigma(19, 30) == T and sigma(T, 12) % (P*S) == 0, 'wrong compulsory chain')
    require(P % 4 == ROWS[-1][1] % 4 == 1 and all(e % 2 == 0 for _, e in ROWS[:-1]),
            'wrong Euler shape')


def historical_scope(x, out, d):
    load = lambda path: json.loads(path.read_bytes())
    local = load(ARCHIVE / 'LocalFrontier.json')
    checkpoint = load(ARCHIVE / 'Continuation' / 'Original28Checkpoint.json')
    old = load(ARCHIVE / 'RemainingObligations.json')
    require(all(z['key'] == KEY and z['status'] == 'OPEN' for z in (local, checkpoint, old)) and
            checkpoint['shard'] == 'P19_I00009' and old['source'] == 'LocalFrontier.json',
            'wrong historical source identity')
    require(40 in local['seconds_remaining']['12'] and 40 in checkpoint['remaining_cells']['12'],
            'h40 absent from historical complement')

    # Regenerate the immediate primary spectrum and affordability tail (not the old leaf prices).
    xp, _, dp = state(ROWS[:-1])
    require(valuation(dp, P) == 1, 'incorrect compulsory primary power')
    prepaid = xp*(dp//P)
    tail = 1
    while prepaid*P**tail <= BOUND:
        tail += 1
    prior = []
    for h in range(1, tail):
        if h % 4 == 3:
            continue
        rows = (*ROWS[:-1], (P, h))
        a, b, unpaid = state(rows)
        if a*unpaid <= BOUND and b <= 2*a and all(valuation(b, q) <= e for q, e in rows):
            prior.append(h)
    ax = local['refined_cells']['12,40']
    first = [h for h in prior if h >= 24]  # LowCellAxes.check(40)
    second = [17, 18, 20, 21, 22]           # ExtraUpperCuts.check(12,40)
    closed = sorted(first + second)
    remaining = sorted(set(prior) - set(closed))
    require(ax['scope'] == SCOPE[:2] and int(ax['owner']) == P and ax['tail'] == tail == 88 and
            ax['proof'] == 'Continuation/F/LowCellAxes.py' and
            ax['proofs'] == ['Continuation/F/ExtraUpperCuts.py'] and set(second) <= set(prior) and
            ax['prior'] == prior and ax['open'] == remaining and ax['closed'] == closed and
            13 in remaining and 'owner=13' not in ax, 'wrong historical owner partition')
    matches = [r for r in old['rows'] if r['scope'][:4] == SCOPE]
    gaps = [[str(p), e - valuation(out, p)] for p, e in ROWS]
    require(matches == [dict(scope=SCOPE, euler_fixed=str(P), required_returns=gaps,
                             unpaid_multiplier_cap=str(BOUND//(x*d)))], 'wrong archived obligation')

    round1 = load(HERE.parent / 'Certificates' / 'Round1.json')
    row_id = '19x30:obligation:' + ':'.join(map(str, SCOPE))
    earlier = [r['id'] for r in round1['euler']['matched_open_rows']] + round1['carrier']['closed_ids']
    require(row_id not in earlier, 'exact obligation already excluded by Round 1')
    return remaining


def odd_minima(order, root, demand, cap):
    require(root != 1 and pow(root, order, P) == 1, 'incorrect prime-order generator')
    residues = [pow(root, j, P) for j in range(1, order)]
    require(len(set(residues)) == order - 1 and 1 not in residues, 'incomplete base roots')
    modulus = P
    prices = []
    for j in range(1, demand + 1):
        b = min(r if r % 2 else r + modulus for r in residues)
        cost = b**(order - 1)
        prices.append(dict(depth=j, odd_min=b, affordable=cost <= cap))
        if cost > cap:
            break  # Any deeper root belongs to one of these same classes.
        nxt = modulus*P
        # Unique lift r + t*m via a first-order binomial expansion mod m*P.
        lifted = []
        for r in residues:
            z = pow(r, order, nxt) - 1
            require(z % modulus == 0, 'base residue not a root')
            inverse = pow(order*pow(r, order - 1, P), -1, P)
            t = (-(z//modulus)*inverse) % P
            w = r + t*modulus
            require(pow(w, order, nxt) == 1, 'invalid lift')
            lifted.append(w)
        residues, modulus = lifted, nxt
    return prices


def audit():
    authenticate()
    x, out, d = state(ROWS)
    still_open = historical_scope(x, out, d)
    debt = ROWS[-1][1] - valuation(out, P)
    contributions = [valuation(sigma(q, e), P) for q, e in ROWS]
    require(contributions == [0, 1, 0, 0] and debt == 12, 'wrong return debt')

    cap = BOUND//x  # Entire unfixed input, deliberately NOT the prepaid multiplier cap.
    nmax = 3231
    require(3**(nmax - 1) <= cap < 3**nmax and nmax < P, 'incorrect length cap')
    factors = (13, 929, 1481, 11941)
    require(P - 1 == 4*prod(factors) and all(map(trial_prime, factors)), 'incorrect P - 1 factorization')
    orders = [k for k in range(3, nmax + 1, 2) if (P - 1) % k == 0]
    roots = {13: 694417785403, 929: 722418652106, 1481: 626455485691}
    require(orders == list(roots), 'order set mismatch')
    tables = {k: odd_minima(k, roots[k], debt, cap) for k in orders}
    affordable = [(k, r['depth'], r['odd_min']) for k, tab in tables.items()
                  for r in tab if r['affordable']]
    require([(k, j) for k, j, _ in affordable] == [(13, j) for j in range(1, 11)],
            'incorrect affordable order/depth coverage')
    base = 55104881921
    require(affordable[0] == (13, 1, base) and all(b >= base**j for _, j, b in affordable),
            'per-unit mass inequality failed')
    lower = x*base**(12*debt)
    require(lower > BOUND and 10**2405 <= lower < 10**2406, 'strict size exclusion failed')
    table_out = {k: [dict(r, odd_min=str(r['odd_min'])) for r in tab] for k, tab in tables.items()}
    return dict(key=KEY, scope=SCOPE, fixed_rows=[[str(q), e] for q, e in ROWS],
                euler_fixed=P, bound_exponent=2400, was_open=True, excluded=True,
                previously_open_heights=still_open, remaining_heights=[h for h in still_open if h != 13],
                fixed_return_contributions=contributions, required_return=debt,
                max_length=nmax, orders=orders, order_depth_minima=table_out,
                input_cap_decimal_floor=len(str(cap)) - 1, n_lower_bound_decimal_floor=2405,
                whole_second_cells_closed=0, whole_first_fibres_closed=0,
                whole_keys_closed=0, whole_shards_closed=0)


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
