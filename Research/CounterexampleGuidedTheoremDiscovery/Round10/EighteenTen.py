"""Cold arithmetic join of compulsory axes on (7,24):f18:g10 only."""
import argparse
from functools import cache
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'Round9'))
from AssistEighteenG10 import C, replay as old_scope, require, sigma

B = 10**2400
BAD = (19, 3)
PIVOT = 184114989462427
AXES = (PIVOT, 2551, 2801, 23, 11)


@cache
def row(q, h):
    return q**h, sigma(q, h)


def state(rows):
    """Return X, D, number of odd exponents for an arithmetically live prefix."""
    vals = [row(q,h) for q,h in rows]
    pool = prod(q for q,_ in rows)
    n = sum(h%2 for _,h in rows)
    if n > 1 or any(h%2 and (q%4 != 1 or h%4 != 1) for q,h in rows):
        return None
    X = prod(x for x,_ in vals)
    raw = prod(s for _,s in vals)
    if gcd(raw*pool, 57) != 1 or raw > 2*X or raw % 2**n:
        return None
    S = raw//2**n
    if any(S % (x*q) == 0 for (q,_),(x,_) in zip(rows,vals)):
        return None
    D = S
    while (g := gcd(D,pool)) > 1:
        D //= g
    return (X,D,n) if X*D <= B else None


def dive(rows, current, axes, budget, stats):
    """False iff the finite arithmetic join is empty; None means budget stop."""
    if not axes:
        return True
    X,D,n = current
    q = axes[0]
    rem = D
    v = 0
    while rem % q == 0:
        rem //= q
        v += 1
    require(v >= 1, 'axis not compulsory')
    # Independent forced-presence budgets: foreign stock D is retained and
    # each forced prime is raised at least to its minimum Euler-compatible power.
    minimum = 1
    for p in axes[1:]:
        require(D%p==0, 'lost distinct compulsory pivot')
        if (n or p%4==3) and D%(p*p):
            minimum *= p
    pressure = X*D*minimum
    h = v
    while pressure <= B:
        if h%2 == 0 or (not n and q%4==h%4==1):
            stats[0] += 1
            if stats[0] > budget:
                return None
            qh = rows+((q,h),)
            nxt = state(qh)
            if nxt is not None:
                z = dive(qh,nxt,axes[1:],budget,stats)
                if z is not False:
                    return z
        h += 1
        pressure *= q
    return False


NEW_OUTPUTS = {
    5:(181,18341), 7:(29,463,30185681), 11:(11,40283),
    13:(1385437,389842987,414831587), 17:(103,1259,12901913), 19:(761,718391),
    23:(1069823,), 25:(101,37501,511012001), 29:(59,8527,40253),
    31:(5333,17006550401), 35:(13707751,), 37:(),
    41:(83,821,4019,82493,153942127), 43:(173,),
}


def replay(budget=8000):
    require(__debug__, 'do not use -O')
    prefix = tuple(old_scope()['scope'])
    initial = state(prefix)
    require(initial and all(C.pc.prime64(q) and initial[1]%q==0 for q in AXES),'missing compulsory pivots')
    from AutoAbsence import child_domain
    report = {}
    require(sigma(*prefix[-1])%PIVOT==0 and PIVOT%4==3, 'wrong new pivot')
    for q in AXES:
        ds, tail = child_domain(list(prefix),BAD,q)
        if q == PIVOT:
            require(tuple(map(int,ds))==(4,6,10,12,16,18,22,24,28,30,34,36,40,42)
                    and tail==90, 'wrong narrowed domain')
        order = tuple(p for p in AXES if p!=q)
        closed, bounded, compatible = [], [], []
        for h,rr in sorted(ds.items(),key=lambda kv:int(kv[0]),reverse=True):
            rows=tuple(rr)
            live=state(rows)
            require(live is not None, 'domain disagreement')
            steps=[0]
            aux = NEW_OUTPUTS[int(h)+1] if q == PIVOT else ()
            require(all(C.pc.prime64(p) and row(q,int(h))[1]%p==0 for p in aux), 'unverified receiver')
            more = tuple(p for p in sorted(aux,reverse=True) if p not in AXES)
            ans=dive(rows,live,more+order,budget,steps)
            if ans is False:
                closed.append(int(h))
            elif ans is None:
                bounded.append(int(h))
            else:
                compatible.append(int(h))
        report[str(q)]={'domain':len(ds),'bare_tail':tail,'closed':sorted(closed),
                        'budget_open':sorted(bounded),'arithmetic_compatible':len(compatible)}
        print(q,report[str(q)],flush=True,file=sys.stderr)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--budget',type=int,default=8000)
    args = parser.parse_args()
    print(json.dumps(replay(args.budget),indent=2))
