"""Independent rechecker for Overnight19222.json.gz.

Does NOT import Compose / PivotCheck forest code: reconstructs the exact forced state from
geometric sums, validates the forest from scratch, and recomputes the constrained lower bound
with a separately written multiplicative DP (same accounting rules as the accepted Compose
forest, transcribed independently).  Prime evidence is replayed with the repository's frozen
integer ECpp primitive `PrimeCheck.level` / `prime64`.

Run:  python -I -S -B -X int_max_str_digits=0 CheckBounds19222.py [packet]
Exit 0 iff the independent arithmetic agrees with the packet and every bound is < 10^2400
(or > 10^2400 for a branch the packet declares closed).
"""
import gzip
import json
import sys
from functools import cache
from math import gcd, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'Research/RootFiveNext'))
import PrimeCheck as pc

B = 10**2400
FROZEN = '495c59f55456a70994ce7848487e0c4e262c1984'
T, R, U, V = 7579985624053, 3705121363, 3789992812027, 108501737266216818637411


def sig(q, h):
    return (q**(h+1)-1)//(q-1)


def val(n, q):
    v = 0
    while n % q == 0:
        n //= q; v += 1
    return v


def nonsupport(x, U_):
    while True:
        g = gcd(x, U_)
        if g == 1:
            return x
        x //= g


def state(rows):
    X = prod(q**h for q, h in rows)
    A = prod(sig(q, h) for q, h in rows)
    odds = sum(h % 2 for q, h in rows)
    assert odds <= 1
    assert all(not (h % 2) or (q % 4 == 1 and h % 4 == 1) for q, h in rows)
    S = prod(sig(q, h)//(2 if h % 2 else 1) for q, h in rows)
    assert A <= 2*X
    assert all(S % q**(h+1) for q, h in rows)
    D = S//gcd(X, S)
    assert gcd(X, D) == 1 and X*D <= B
    return X, A, S, D


def floor10(n):
    k = max(0, (n.bit_length()-1)*30103//100000)
    while 10**k > n:
        k -= 1
    while 10**(k+1) <= n:
        k += 1
    return k


def lower_bound(rows, roots, owners, head, book):
    """Independent multiplicative DP for the accepted forest accounting."""
    rows = list(rows)
    locked = sum(h % 2 for q, h in rows)
    fixed_euler = locked > 0
    X, A, S, D = state(rows)
    base = X*D // prod(q**val(D, q) for q in roots)
    U_ = X*D*prod(owners)
    kids = {}
    for ch, pa in owners.items():
        kids.setdefault(pa, []).append(ch)
    U2 = {z: prod(kids.get(z, ())) for z in set(roots) | set(owners)}
    memo = {}

    def node(z, h, m):
        key = (z, h, m)
        if key in memo:
            return memo[key]
        if m == 1:
            if fixed_euler:
                r = node(z, h, 3)
            else:
                best = node(z, h, 3)
                if z % 4 == 1:
                    best = min(best, node(z, h, 2))
                r = best
            memo[key] = r
            return r
        sp = (m == 2)
        step = 4 if sp else 2
        f = h + ((1-h) % 4 if sp else h % 2)
        best = B+1
        count = 0
        while count < head:
            size = z**f
            if size >= best:
                break
            count += 1
            Sf = sig(z, f)//(2 if sp else 1)
            C = nonsupport(Sf, U_)
            value = size*C
            live = gcd(Sf, U2.get(z, 1))
            marked = None
            for q in kids.get(z, ()) if live > 1 else ():
                if live % q:
                    continue
                a = val(Sf, q)
                full = node(q, a, 0)
                value *= full
                if m == 3:
                    r = full - node(q, a, 1)
                    if r > 0 and (marked is None or r*marked[2] > marked[3]*full):
                        marked = (q, a, full, r)
            if marked is not None:
                value = value//marked[2]*(marked[2]-marked[3])
            if value < best:
                best = value
            f += step
        if z**f < best:
            best = z**f
        memo[key] = best
        return best

    cs = {q: max(1, val(D, q)) for q in roots}
    vals = {q: node(q, h, 0) for q, h in cs.items()}
    w = base*prod(vals.values())
    b = w
    if not fixed_euler:
        for q in roots:
            cand = w//vals[q]*node(q, cs[q], 1)
            if cand < b:
                b = cand
    return b


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE/'Overnight19222.json.gz'
    packet = json.loads(gzip.decompress(path.read_bytes()))
    assert packet['frozen'] == FROZEN and packet['B_power10'] == 2400
    assert (packet['constants']['T'], packet['constants']['R'],
            packet['constants']['U'], packet['constants']['V']) == (T, R, U, V)
    book = packet['ecpp']
    seen = set()

    @cache
    def prime(q):
        n = q
        if n < 2**64:
            assert pc.prime64(n)
            return True
        arr = book[str(q)]
        seen.add(str(q))
        for step in arr:
            assert step[0] == n
            n = pc.level(*step)
        assert pc.prime64(n)
        return True

    assert len(packet['branches']) == 5
    for z in (T, R, U, V):
        if z >= 2**64:
            prime(z)
    for br in packet['branches']:
        P = tuple(tuple(x) for x in br['prefix'])
        assert P[0] == (19, 222)
        X, A, S, D = state(P)
        roots = [int(z) for z in br['roots']]
        owners = {int(a): int(b) for a, b in br['owners']}
        head = int(br['head'])
        # independent forest validation
        K = set(roots)
        Vnodes = K | set(owners)
        assert len(K) == len(roots) and len(owners) == len(br['owners'])
        assert not K & set(owners)
        assert all(prime(z) and z not in dict(P) for z in Vnodes)
        assert all(D % z == 0 for z in K)
        assert all(D % ch and ch not in dict(P) and pa in Vnodes for ch, pa in owners.items())
        kids = {}
        for ch, pa in owners.items():
            kids.setdefault(pa, []).append(ch)
        seen_nodes = set()
        todo = list(K)
        while todo:
            z = todo.pop()
            assert z not in seen_nodes
            seen_nodes.add(z)
            todo.extend(kids.get(z, ()))
        assert seen_nodes == Vnodes
        b = lower_bound(P, roots, owners, head, book)
        assert floor10(b) == int(br['floor10']), (floor10(b), br['floor10'])
        if br.get('closed'):
            assert b > B
            print('CLOSED', P, 'independent floor', floor10(b), flush=True)
        else:
            assert b < B
            print('OPEN', P, 'independent floor', floor10(b), '(<2400)', flush=True)
    assert seen == set(book)
    print('PASS independent recheck: 5 exact branches agree, all bounds < 10^2400 (no closure)', flush=True)


if __name__ == '__main__':
    main()
