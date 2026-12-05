"""Exact signed support split for (3,12):A; no discovery or file writes."""
from functools import cache
from hashlib import sha256
from math import prod
from pathlib import Path
import json
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / 'ProofTreeV22'))
from Verify import (JOINT_DEN, _arithmetic, _floor_log, _joint_logs, _log_bounds,
                    _prime, _road_children, _sieve, _vp, State)

P, E, BOUND = 398581, 797161, 10**2400
FIXED = ((3, 12), (P, 102), (E, 1))
BANS = frozenset({7, 11, 13, 19, 31})
HORIZON = 10_000
# Witnesses are checked, not assumed. Add a dual here only after exact replay.
ROOT_DUAL = (1100, -800_000_000, 137)
CHILD_DUAL = ROOT_DUAL[:2]
ROOT_NAMES = (5, 17, 23, 29, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79,
              83, 89, 97, 101, 103, 107, 109, 113, 127, 131)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sigma(p, e):
    return (p**(e+1)-1)//(p-1)


def emission(q, n, p):
    # For p prime, evaluate divisibility of (q^n−1)/(q−1) modulo p.
    return n % p == 0 if q % p == 1 else pow(q, n, p) == 1


@cache
def setup():
    require(__debug__, 'the inherited arithmetic requires assertions')
    require(all(_prime(p) for p in (*BANS, 3, P, E)), 'prime labels')
    require(sigma(3, 12) == E and sigma(E, 1) == 2*P and E % 4 == 1, 'Euler link')
    state = State(FIXED, frozenset(), BANS)
    ar = _arithmetic(state)
    require(state.euler and not ar.conflict, 'fixed Euler scope')
    require(ar.x == prod(q**a for q, a in FIXED), 'fixed product')
    require(ar.d == sigma(P, 102), 'remaining compulsory divisor')
    g, w, sat = (e - _vp(ar.sigma, q)[0] for q, e in (FIXED[1], FIXED[0], FIXED[2]))
    require((g, w, sat) == (101, 12, 0), 'exact debts')
    cap = BOUND//ar.x
    require(_floor_log(cap, 5)+1 < P, 'nonramified target valuations')
    return state, ar, cap, g, w


def rebate_bank():
    """Use the frozen proof of nonnegative weight-two cost outside its bank."""
    hist = RESEARCH / 'AstraFinalAfternoon2400/Three'
    pins = {
        'CleanPrice.py': 'a2c78aa2169026f0a2607eae2f60578db8b0bbc032286a5e6246463eb82c28cc',
        'Prices.py': '8128d22e9c384bdc3977e42101a57dbd2d3cbdc60ae55250f402724be26e7e33',
    }
    for name, want in pins.items():
        require(sha256((hist/name).read_bytes().replace(b'\r\n', b'\n')).hexdigest() == want,
                f'frozen scalar price source {name}')
    sys.path.insert(0, str(hist))
    try:
        from CleanPrice import price2
        _, bank = price2(FIXED, P)
    finally:
        sys.path.pop(0)
    require(set(bank) == {1093} and max(bank) <= HORIZON, 'all rebate bases explicitly included')
    return bank


@cache
def model(cut):
    state, ar, cap, gap, want = setup()
    bank = rebate_bank()
    bases = [q for q in _sieve(HORIZON) if q not in (BANS | {3, P, E})]
    candidates = tuple(q for q in bases if q < cut)
    require(all(ar.d % q for q in candidates), 'not an untracked compulsory base')
    match = tuple(_road_children(state, ar, cut))
    require(tuple(next(iter(s.present)) for s in match) == candidates, 'ordered partition')
    require(all(s.ban == BANS | frozenset(candidates[:i]) for i, s in enumerate(match)),
            'ordered sibling bans')
    up = _log_bounds(P, 1)[1]
    rows = []
    # The masks bundle only true arithmetic consequences of an exponent a:
    # its odd geometric sum cannot emit a preceding absent candidate.
    for q in bases:
        qlo, qhi = _joint_logs(q)
        top = _floor_log(cap, q)
        menu = []
        for a in range(2, top+1, 2):
            n = a+1
            if any(emission(q, n, p) for p in BANS | {E}):
                continue
            v = _vp(n, 3)[0] if q % 3 == 1 else 0
            j = 0
            if q % P != 1 and pow(q, n, P) == 1:
                j, mod = 1, P*P
                while pow(q, n, mod) == 1:
                    j += 1
                    mod *= P
            if j > gap or v > want:
                continue
            first = next((i for i, p in enumerate(candidates) if emission(q, n, p)),
                         len(candidates))
            menu.append((a*qlo - 2*j*up, v, first))
        rows.append((q, qhi, tuple(menu)))
    tail_count = _floor_log(cap, HORIZON+1)//2
    tail = tail_count * _joint_logs(HORIZON+1)[1]
    need = _log_bounds(2*ar.x, ar.sigma)[0]
    volume = _log_bounds(cap, P**(2*gap))[1]
    return candidates, tuple(rows), need, volume, want, tail, tail_count, tuple(bank)


def signed(model_data, mu, eta):
    require(mu > 0 and eta <= 0, 'negative tail cost or upper 3-credit')
    _, rows, need, volume, want, tail, *_ = model_data
    return JOINT_DEN*(need + eta*want - tail)-mu*volume


def score(m, mu, eta, i=None):
    """Integer contradiction margin for no-short-base or a single sibling."""
    candidates, rows, *_ = m
    start = signed(m, mu, eta)
    if i is None:
        mandatory = None
        # The no-short-base case uses no candidate emissions in the cut, so
        # it is a deliberately weaker, separately bound baseline comparison.
        blocked = frozenset(candidates)
        mask_index = 0
    else:
        require(0 <= i < len(candidates), 'not a sibling')
        mandatory = candidates[i]
        blocked = frozenset(candidates[:i])
        mask_index = i
    if mandatory is not None:
        require(any(q == mandatory for q, _, _ in rows), 'mandatory named base missing from model')
    for q, ah, heights in rows:
        if q in blocked:
            continue
        opt = [JOINT_DEN*(ah + eta*v)-mu*c for c, v, first in heights if first >= mask_index]
        if q == mandatory:
            if not opt:
                return None  # true required row has no compatible height
            start -= max(opt)  # essential: a negative required score is not refunded
        elif opt:
            start -= max(0, max(opt))
    return start


def replay(*, with_baseline=False):
    mu, eta, cut = ROOT_DUAL
    m = model(cut)
    names, rows, _, _, _, _, count, bank = m
    root_margin = score(m, mu, eta)
    require(root_margin is not None and root_margin > 0, 'uncertified root cutoff')
    require(names == ROOT_NAMES, 'unexpected root complement')
    excluded, open_names = {}, []
    for i, q in enumerate(names):
        margin = score(m, *CHILD_DUAL, i)
        if margin is None or margin > 0:
            excluded[str(q)] = {'margin': margin, 'dual': list(CHILD_DUAL)}
        else:
            open_names.append(q)
    old = None
    if with_baseline:
        from Frontier import open_queries
        from Verify import _seed, verify_summary
        seed = open_queries()['3x12.A'].seed()
        require(_seed(seed) == (BOUND, setup()[0]), 'stock scope')
        stock = verify_summary(seed, 'V22CERT1\njoint-exact 228 20000 10000 3 500 -330000000 40\n' + 'open\n'*42)
        require(stock.open_leaves == 42 and len(stock.open_queries) == 42, 'stock predecessor')
        stock_qs = [next(iter(q.present)) for q in stock.open_queries]
        require(stock_qs[:len(names)] == list(names), 'same ordered stock prefix')
        require(all(q.exact == FIXED and q.present == {stock_qs[i]}
                    and q.ban == BANS | set(stock_qs[:i])
                    for i, q in enumerate(stock.open_queries)), 'stock sibling scopes')
        old = {'siblings': stock_qs, 'refined_cutoff_removed': sorted(set(stock_qs)-set(names))}
    return {'scope': [list(row) for row in FIXED], 'bans': sorted(BANS),
            'bound': '10^2400', 'root_cutoff': cut, 'root_dual': [mu, eta], 'root_margin': root_margin,
            'tail_row_count': count, 'rebate_bases': list(bank), 'ordinary_named_bases': len(rows),
            'stock': old, 'root_siblings': list(names), 'excluded_siblings': excluded,
            'open_siblings': open_names, 'whole_A_closed': not open_names}


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--with-baseline', action='store_true')
    args = ap.parse_args()
    print(json.dumps(replay(with_baseline=args.with_baseline), indent=2))
