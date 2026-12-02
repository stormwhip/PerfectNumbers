"""Replay the (3,12):B support restriction. No complete exclusion is claimed.

The existing CleanPrice weight-two theorem proves every affordable ordinary
row outside its finite rebate bases has nonnegative adjusted log mass. This
script regenerates that bank on the exact pinned B state, then recomputes a
signed lower bound against the finite row menu and the full distinct-row tail.
"""
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Frontier import open_queries
from Verify import (JOINT_DEN, _arithmetic, _floor_log, _joint_logs,
                    _log_bounds, _road_children, _seed, _sieve, _vp)


def verify_partition():
    if not __debug__:
        raise ValueError("run with assertions enabled")
    hist = HERE.parent / "AstraFinalAfternoon2400/Three"
    for filename, expected in (
        ("CleanPrice.py", "a2c78aa2169026f0a2607eae2f60578db8b0bbc032286a5e6246463eb82c28cc"),
        ("Prices.py", "8128d22e9c384bdc3977e42101a57dbd2d3cbdc60ae55250f402724be26e7e33"),
    ):
        assert sha256((hist / filename).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected
    sys.path.insert(0, str(hist))
    from CleanPrice import price2
    bound, st = _seed(open_queries()["3x12.B"].seed())
    ar = _arithmetic(st)
    p, mu, eta, cut, horizon = 398581, 1352, -938020961, 110, 10_000
    x, cap = ar.x, bound // ar.x
    exact = dict(st.exact)
    gap = exact[p] - _vp(ar.sigma, p)[0]
    want = exact[3] - _vp(ar.sigma, 3)[0]
    assert st.euler and want == 12 and gap == 107 and exact[797161] == _vp(ar.sigma, 797161)[0]
    assert not ar.conflict and not st.present and 5**(p-1) > cap
    _, rebates = price2(st.exact, p)
    assert rebates == {1093: Fraction(p*p, 1093**2)} and max(rebates) <= horizon
    excluded = st.ban | exact.keys()
    primes = [q for q in _sieve(horizon) if q not in excluded]
    lneed = _log_bounds(2*x, ar.sigma)[0]
    uadjust = _log_bounds(cap, p**(2*gap))[1]
    up = _log_bounds(p, 1)[1]
    tail = (_floor_log(cap, horizon+1)//2) * _joint_logs(horizon+1)[1]
    margin = JOINT_DEN * (lneed + eta*want - tail) - mu*uadjust
    for q in primes:
        if q < cut:
            continue
        lq, uq = _joint_logs(q)
        max_gain = 0  # Absence is allowed even for a forced prime (relaxation).
        for a in range(2, _floor_log(cap,q)+1, 2):
            n = a+1
            if any((n % z == 0 if q % z == 1 else pow(q,n,z) == 1)
                   for z in st.ban | {797161}):
                continue
            v3 = _vp(n,3)[0] if q % 3 == 1 else 0
            j = 0
            if q % p != 1 and pow(q,n,p) == 1:
                j, m = 1, p
                while pow(q,n,m*p) == 1:
                    m *= p
                    j += 1
            if j <= gap and v3 <= want:
                gain = JOINT_DEN*(uq+eta*v3) - mu*(a*lq-2*j*up)
                max_gain = max(max_gain,gain)
        margin -= max_gain
    candidates = [q for q in primes if q < cut]
    children = list(_road_children(st, ar, cut))
    assert margin == 70296021225193080 and len(candidates) == len(children) == 22
    return bound, children, candidates, margin


def main():
    _, _, candidates, margin = verify_partition()
    print(f"PASS exact B ordered road partition, {len(candidates)} candidate children; strict margin {margin}")
    print(candidates)
    print("OPEN: child obligations have not been discharged")


if __name__ == "__main__":
    main()
