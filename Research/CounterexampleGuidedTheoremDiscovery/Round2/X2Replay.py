"""Standalone finite-source replay. Run from any cwd with python -I -S -B."""
import json
from collections import Counter
from math import gcd, isqrt, prod
from pathlib import Path

B = 10**2400
P, Q = 9163816273, 111753857
T = 243270318891483838103593381595151809701
W = 1517447385988826624856071573502814124388188817307601190223067900871037679977
ROWS = {19: 30, 719850697: 2, 43534329360652033: 2, T: 2, W: 6, P: 1, Q: 2}
HINTS = (3, 13, 41, 43, 181, 499, 15901, 38167, 38239, 346147, 418699, 18848953, 36079829281)


def sigma(p, e):
    return (p**(e+1)-1)//(p-1)


def val(n, p):
    k = 0
    while n % p == 0:
        k += 1
        n //= p
    return k


def cap(c, e):
    # Greatest r satisfying c*r**e < B*Q.
    l, h = 0, 1 << ((B*Q//c).bit_length()//e+1)
    while h-l > 1:
        m = (l+h)//2
        if c*m**e < B*Q:
            l = m
        else:
            h = m
    assert c*l**e < B*Q <= c*(l+1)**e
    return l


def prime(n):
    return n == 2 or (n > 2 and n%2 != 0 and all(n%d for d in range(3,isqrt(n)+1,2)))


def roots(d):
    w = next(pow(a, (Q-1)//d, Q) for a in range(2,Q) if pow(a, (Q-1)//d,Q) != 1)
    out = sorted(pow(w,j,Q) for j in range(1,d))
    assert len(set(out)) == d-1 and all(r != 1 and pow(r,d,Q) == 1 for r in out)
    return [r if r%2 else r+Q for r in out]


def chain(rows, hints, banned):
    """One exact named-row refinement and nonrecursive mandatory input products."""
    X = prod(p**e for p,e in rows.items())
    O = prod(sigma(p,e) for p,e in rows.items())//2
    if any(O % p == 0 for p in banned) or any(val(O,p) > e for p,e in rows.items()):
        return 'output'
    D = O//gcd(O,X)
    M = X*D
    if M > B:
        return 'size'
    spectrum = {}
    for p in hints:
        if D % p:
            continue
        c = val(D,p)
        good = []
        for e in range(c+(c%2), (B//M).bit_length()+c+1, 2):
            cost = p**(e-c)
            if M*cost > B:
                break
            s = sigma(p,e)
            if all(s % q for q in banned) and all(val(O,t)+val(s,t) <= h for t,h in rows.items()):
                good.append((e,cost))
        if not good:
            return 'empty_spectrum'
        spectrum[p] = good
    C = prod(z[0][1] for z in spectrum.values())
    if M*C > B:
        return 'mandatory_product'
    if not spectrum:
        return None
    # Choose one genuine forced prime. Independently check all its affordable
    # heights including each new output and the remaining known parity costs.
    p = max(spectrum)
    for e,cost in spectrum[p]:
        if M*(C//spectrum[p][0][1])*cost > B:
            break
        rr = {**rows,p:e}
        xx, oo = X*p**e, O*sigma(p,e)
        dd = oo//gcd(oo,xx)
        mm = xx*dd
        if mm > B:
            continue
        low = 1
        for q in hints:
            if q not in rr and dd % q == 0 and val(dd,q)%2:
                low *= q
        if mm*low <= B:
            return None
    return 'one_factor_chain'


def replay():
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    assert all(prime(p) for p in (*HINTS,P,Q,67,83,157))
    ds = (67,83,157)
    assert Q-1 == 128*prod(ds) and 67*83 > 5031 and Q > 5031 and 3**5031 > B
    assert P%4 == 1 and [p for p,e in ROWS.items() if e%2] == [P]
    X = prod(p**e for p,e in ROWS.items())
    S = prod(sigma(p,e) for p,e in ROWS.items())
    assert S%4 == 2 and val(S,Q) == 1
    assert all(p != d and (p-1)%d for p in ROWS if p != Q for d in ds)
    O = S//2
    D = O//gcd(O,X)
    ans = {}
    for d in ds:
        both, new = cap(X,2*d-2), cap(X*D,2*d-2)
        examined = Counter()
        hits = []
        reason = Counter()
        remains = []
        for r0 in roots(d):
            for r in range(r0,both+1,2*Q):
                examined['odd_representatives'] += 1
                paid = D%r == 0
                if paid:
                    examined['prepaid_divisors_including_composites'] += 1
                if not paid and r > new:
                    continue
                examined['prepaid_or_under_new_cap'] += 1
                if r in ROWS or not prime(r) or pow(r,d,Q**2) == 1:
                    continue
                examined['prime_exact_Q_depth_one'] += 1
                V = sigma(r,d-1)//Q
                assert V%Q and gcd(V,X*r)==1
                D0 = D//r**val(D,r)
                for e in range(d-1,5031,2*d):
                    # Exact r parity and the additive outputs of distinct rows.
                    if X*D0*V*r**max(e,val(D,r)) > B:
                        break
                    hits.append([r,e])
                    rows = {**ROWS,r:e}
                    why = chain(rows,HINTS,())
                    if why is None:
                        why = chain(rows,HINTS,(5,7))
                        if why:
                            why = 'with_inherited_5_7_absences/'+why
                    if why:
                        reason[why] += 1
                    else:
                        remains.append([r,e])
        ans[str(d)] = dict(cap_any=both,cap_unpaid=new,examined=dict(examined),
                           after_source_cut=sorted(hits),chain_exclusions=dict(reason),
                           remaining_with_inherited_bans=sorted(remains))
    return dict(scope=[2,6,2,719850697,2,P,1,Q,2], fixed_rows=[[str(p),e] for p,e in ROWS.items()],
                budget='10^2400', fixed_return_deficits={str(p):e-val(O,p) for p,e in ROWS.items()},
                orders=ans, whole_height_closed=not any(a['remaining_with_inherited_bans'] for a in ans.values()))


if __name__ == '__main__':
    import sys
    receipt = json.dumps(replay(), indent=2, sort_keys=True)+'\n'
    path = Path(__file__).with_name('X2Receipt.json')
    if sys.argv[1:] == ['--write']:
        path.write_bytes(receipt.encode('ascii'))
    elif sys.argv[1:] == ['--check']:
        assert path.read_bytes() == receipt.encode('ascii')
    elif sys.argv[1:]:
        raise SystemExit('expected --write, --check, or no argument')
    print(receipt, end='')
