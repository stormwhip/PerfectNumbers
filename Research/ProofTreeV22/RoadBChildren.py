"""Replay full least-present children of the pinned (3,12):B road.

The prefix partition is certified separately by RoadB. Here every unlisted
ordinary row above the finite horizon has nonpositive reduced gain, by a
complete bounded census of exact-order Hensel classes.
"""
from fractions import Fraction
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from RoadB import verify_partition
from Verify import (JOINT_DEN, LN2, _arithmetic, _floor_log, _joint_logs,
                    _local_checker, _log_bounds, _prime, _sieve, _vp)

P, CAP_PRIME, HORIZON = 398581, 797161, 20000
GAP, WANT = 107, 12
MU, ETA = 1352, -938020961
EXPECTED = {89: 32895757471995224, 97: 210333564197087192, 101: 400467901533285848,
            103: 554927465916550168, 107: 690339233111764632, 109: 822602277062766744}


def _menu(bound, state, ar, candidates):
    lte = _local_checker("LTESupply")
    exact = dict(state.exact)
    assert _prime(P) and exact == {3: 12, P: 108, CAP_PRIME: 1} and state.euler and not ar.conflict
    assert [exact[z] - _vp(ar.sigma, z)[0] for z in (P, 3, CAP_PRIME)] == [GAP, WANT, 0]
    cap, headroom = bound // ar.x, bound // (ar.x * ar.d)
    assert _floor_log(cap, 5) + 1 < P and ar.d % 3 and ar.d % P
    excluded, zero = state.ban | exact.keys(), state.ban | {CAP_PRIME}
    powers = [P**j for j in range(GAP + 1)]

    # If the actual adjusted log cost is at least log(2), the tail score
    # is <= 0. All other tail rows have j>0, and d|(a+1) implies d-1<=a.
    assert MU > 0 and ETA <= 0 and JOINT_DEN * _joint_logs(HORIZON+1)[1] <= MU * LN2[0]
    retained = set()
    probes = 0
    for d in lte._orders(P-1):
        if d == 1 or d % 2 == 0 or 5**(d-1) > min(cap, 2*powers[-1]**2):
            continue
        for _, m, roots in lte._root_ladder(P, d, GAP):
            upper = min(cap, 2*m*m-1)
            if 5**(d-1) > upper:
                continue
            # All lifted representatives are nondecreasing as the modulus grows.
            if min(roots)**(d-1) > cap:
                break
            for r in roots:
                q = r + max(0, (HORIZON + m - r)//m)*m
                while q**(d-1) <= upper:
                    probes += 1
                    if probes > 50000:
                        raise ValueError("reduced-gain tail exceeded its work cap")
                    # Every excluded continuation is impossible for a prime
                    # sender; Fermat passes are merely candidates, not primes.
                    if (q % 2 and q not in excluded and not lte._small_composite(q)
                            and not any((d % z == 0 if q % z == 1 else pow(q,d,z) == 1) for z in zero)
                            and pow(2,q-1,q) == 1):
                        retained.add(q)
                    q += m
    def odd_order(q, z):
        if q % z == 1:
            return z  # In the unramified order-1 case use the LTE index test.
        return next((o for o in orders[z] if o > 1 and o % 2 and pow(q,o,z) == 1), 2)

    orders = {z: lte._orders(z-1) for z in zero | {P} | set(candidates)}
    records = {}
    up = _log_bounds(P, 1)[1]
    for q in (*[q for q in _sieve(HORIZON) if q not in excluded], *sorted(retained)):
        top = min(_floor_log(cap,q), _vp(ar.d,q)[0]+_floor_log(headroom,q))
        blocked = [odd_order(q,z) for z in zero]
        extra = [odd_order(q,z) for z in candidates]
        order = odd_order(q,P)
        lq, uq = _joint_logs(q)
        depth = 0
        if order <= top+1 and order % 2:
            m = P
            while depth <= GAP and pow(q,order,m) == 1:
                m *= P
                depth += 1
        costs = {}
        for a in range(2, top+1, 2):
            n = a+1
            if any(n % o == 0 for o in blocked):
                continue
            j = depth if n % order == 0 else 0
            s = _vp(n,3)[0] if q % 3 == 1 else 0
            if j > GAP or s > WANT or (q > HORIZON and (not j or q**a >= 2*powers[j]**2)):
                continue
            if q <= HORIZON:
                floor = a*lq - 2*j*up
            else:
                ratio = Fraction(q**a, powers[j]**2)
                floor = (_log_bounds(ratio.numerator, ratio.denominator)[0] if ratio >= 1 else
                         -_log_bounds(ratio.denominator, ratio.numerator)[1])
            first = next((i for i,o in enumerate(extra) if n % o == 0), len(extra))
            key = (s, first)
            costs[key] = min(costs.get(key, floor), floor)
        records[q] = (uq, costs)
    return records, retained


def reduced_three_margin(bound, state, ar):
    """Strict directed margin, or None on an unsupported state."""
    required_bans = {7, 11, 13, 19, 31}
    if (not __debug__ or bound != 10**2400 or dict(state.exact) != {3: 12, P: 108, CAP_PRIME: 1}
            or not required_bans <= state.ban or len(state.ban) > 32 or len(state.present) > 32
            or any(q > HORIZON for q in state.ban | state.present) or ar.conflict):
        return None
    try:
        data, _ = _menu(bound, state, ar, ())
    except (AssertionError, ValueError):
        return None
    need = _log_bounds(2*ar.x, ar.sigma)[0]
    budget = _log_bounds(bound//ar.x, P**(2*GAP))[1]
    margin = JOINT_DEN*(need + ETA*WANT) - MU*budget
    for q, (abundancy, costs) in data.items():
        if not costs:
            if q in state.present:
                # No affordable exponent is stronger, but keep this narrow.
                return None
            continue
        best = max(JOINT_DEN*(abundancy + ETA*j) - MU*v for (j, _),v in costs.items())
        margin -= best if q in state.present else max(0, best)
    return margin if state.present <= data.keys() else None


def verify_children():
    if not __debug__:
        raise SystemExit("run with assertions enabled")
    bound, states, candidates, _ = verify_partition()
    assert len(states) == len(candidates) == 22
    state = states[0]
    assert state.ban == {7, 11, 13, 19, 31}
    assert all(s.exact == state.exact and s.present == {q} and s.ban == state.ban | set(candidates[:i])
               for i, (q,s) in enumerate(zip(candidates, states)))
    ar = _arithmetic(state)
    data, retained = _menu(bound, state, ar, candidates)
    need = _log_bounds(2*ar.x, ar.sigma)[0]
    budget = _log_bounds(bound//ar.x, P**(2*GAP))[1]
    initial = JOINT_DEN*(need + ETA*WANT) - MU*budget
    closed = {}
    for i, (q0, s) in enumerate(zip(candidates, states)):
        margin = initial
        for q, (abundancy, costs) in data.items():
            if q in s.ban:
                continue
            gains = [JOINT_DEN*(abundancy + ETA*j) - MU*v
                     for (j, first),v in costs.items() if i <= first]
            if not gains:
                if q == q0:
                    raise ValueError("missing mandatory row in expected replay")
                continue
            best = max(gains)
            margin -= best if q == q0 else max(0, best)
        if margin > 0:
            closed[q0] = margin
    assert closed == EXPECTED, closed
    from RoadBEdges import replay_edges
    edges=replay_edges(bound,states,candidates)
    assert closed.keys().isdisjoint(edges)
    closed.update(edges)
    opened = tuple(q for q in candidates if q not in closed)
    ledger = json.loads((HERE / "Results.json").read_bytes())["scoped_replays"]["3x12.B"]
    assert ledger["replay"] == "RoadBChildren.py" and ledger["closed"] == sorted(closed) and ledger["remaining"] == len(opened)
    return closed, opened, retained


if __name__ == "__main__":
    closed, open_children, tail = verify_children()
    print("PASS full least-present children:", closed, "; checked tail bases:", sorted(tail))
    print("OPEN remaining ordered children:", list(open_children))
