"""Exact paired Q/P return classes; repeat-base relaxation of input product."""
import argparse
from functools import cache
import json
from math import gcd, lcm, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Round4'))
from LowSeven import B, C, MAX_LEN, PIVOTS, Q, allowed, child_domain, over_two, replay, roots, sig, val


def level(n):
    return len(str(n))-1


def parity_length(ds, euler):
    """Least divisor of any allowed actual length in this class."""
    length = lcm(*ds)
    if euler:
        return length if length%4==2 else 2*length if length%2 else None
    return length if length%2 else None


def exact_return(r, h, q, k):
    # q > h; the base=1 case never contributes, including when k=0.
    if r%q == 1:
        return not k
    if not k:
        return pow(r,h,q)!=1
    return pow(r,h,q**(k+1))!=1


@cache
def crt_residues(q,p,d,e,i,j):
    m,n = q**i,p**j
    inv = pow(m,-1,n)
    return tuple(a+m*((b-a)*inv%n) for a in roots(q,d,i) for b in roots(p,e,j))


def collect(rows, q, p, bans):
    X = prod(r**a for r,a in rows)
    S = prod(sig(r,a) for r,a in rows)
    a,b = (dict(rows)[r]-val(S,r) for r in (q,p))
    assert a>=0 and b>=0 and q>MAX_LEN and p>MAX_LEN
    cap = B//X
    fixed_euler = any(h%2 for r,h in rows)
    eulers = (0,) if fixed_euler else (0,1)
    O = S//(2 if fixed_euler else 1)
    D = O//gcd(O,X)
    excluded = set(dict(rows)) | {1,*bans}
    least = {}

    @cache
    def source(d,e,i,j,u):
        h = parity_length((d,e),u)
        if h is None or h>MAX_LEN:
            return None
        assert i or j
        if i and j:
            cls, mod = crt_residues(q,p,d,e,i,j), q**i*p**j
        elif i:
            cls, mod = roots(q,d,i), q**i
        else:
            cls, mod = roots(p,e,j), p**j
        parity = 4 if u else 2
        inv = pow(mod,-1,parity)
        cheapest = cap+1
        for r in cls:
            r += mod*((1-r)*inv%parity)
            # This is monotone within an arithmetic progression. No assumed
            # least prime or distribution theorem; search ends at exact cap.
            while (cost:=r**(h-1)) < cheapest and cost<=cap:
                if (r not in excluded and allowed(r,h,bans)
                    and exact_return(r,h,q,i) and exact_return(r,h,p,j)
                    and (r>=2**64 or C.pc.prime64(r))):
                    cheapest = cost
                    break
                r += mod*parity
        return None if cheapest>cap else cheapest

    @cache
    def usable(qty, size, u):
        if not qty:
            return ()
        target = q if size==0 else p
        types = []
        for d in range(2,MAX_LEN+1):
            h = parity_length((d,1),u)
            if (target-1)%d or h is None or h>MAX_LEN:
                continue
            # A quick, necessary affordability filter; ignoring parity and
            # the residue's lifted exactness can only admit extra classes.
            for i in range(1,qty+1):
                if min(roots(target,d,i))**(h-1)>cap:
                    break
                types.append((d,i))
        return tuple(types)

    for u in eulers:
        qs, ps = usable(a,0,u), usable(b,1,u)
        for d,i in (*qs,(1,0)):
            for e,j in (*ps,(1,0)):
                if not(i or j):
                    continue
                if i and j:
                    # Joint length is at least both single lengths. Avoid
                    # constructing huge Cartesian products that cannot fit.
                    h = parity_length((d,e),u)
                    if h is None or h>MAX_LEN or max(min(roots(q,d,i)),min(roots(p,e,j)))**(h-1)>cap:
                        continue
                cost = source(d,e,i,j,u)
                if cost is not None:
                    st = (i,j,u)
                    least[st] = min(least.get(st,cap+1),cost)
    dp = {(0,0,0):(1,0)}
    for s in range(a+b+1):
        for i in range(max(0,s-b),min(s,a)+1):
            j=s-i
            for u in eulers:
                cur=dp.get((i,j,u))
                if cur is None:
                    continue
                for (k,m,v),cost in least.items():
                    nxt = (i+k,j+m,u+v)
                    if nxt[0]<=a and nxt[1]<=b and nxt[2] in eulers and cur[0]*cost<=cap:
                        dp[nxt]=min(dp.get(nxt,(cap+1,0)),(cur[0]*cost,cur[1]+bool(k*m)))
    size,shared = min(dp.get((a,b,u),(cap+1,0)) for u in eulers)
    return {'quota':[a,b], 'closed':size>cap, 'input_floor':None if size>cap else level(X*size),
            'bare_floor':level(X*D), 'classes':len(least),'shared_classes':sum(bool(i*j) for i,j,u in least),
            'minimizer_shared_rows':None if size>cap else shared,
            'states':len(dp)}


def run(fixed=False):
    old = replay(True)
    out={}
    for f,p in PIVOTS.items():
        out[f]={}
        for g in old[f]['open']:
            rows=[(7,24),(Q,f),(p,g)]
            bans=tuple(old[f]['return'][str(g)]['bans'])
            res=collect(rows,Q,p,bans)
            res['single_floors']=[old[f]['return'][str(g)]['cuts'][str(t)][1]['input_floor'] for t in (Q,p)]
            res['combined_floor']=None if res['closed'] else max(res['input_floor'],res['bare_floor'],*res['single_floors'])
            if fixed:
                res['fixed'] = fixed_rows(f,g,rows,p,bans)
            out[f][g]=res
    return out


def fixed_rows(f,g,rows,p,bans):
    """Close local obstructions across one small axis; pair-price its first eight."""
    candidates = (3,5,17)
    S = prod(sig(r,h) for r,h in rows)
    s = next((r for r in candidates if S%r==0 and r not in bans),None)
    if s is None:
        return None
    assert C.pc.prime64(s)
    kids,tail = child_domain(rows,bans,s)
    first = list(kids)[:8]
    cuts={}
    local_closed=[]
    targets=(3,5,11,13,17,23,29,31)
    assert all(C.pc.prime64(t) for t in targets)
    for h,rr in kids.items():
        # Local output-prefix abundance and absence on ALL direct children.
        SS = S*sig(s,int(h))
        fixed_odd = any(j%2 for r,j in rr)
        ban5 = f==2 and (SS%3==0 or s==3) and 5 not in bans
        bb = (*bans,5) if ban5 else bans
        reason=None
        if ban5 and (SS%5==0 or s==5):
            reason = {'closed':True,'reason':'expanded_absence'}
        else:
            extra=[]
            for t in targets:
                if t not in dict(rr) and SS%t==0:
                    extra.append((t,max(val(SS,t),2 if t%4==3 or fixed_odd else 1)))
            # Exact monotone lower bound, cutting operands for high h.
            if over_two([*((r,min(j,24)) for r,j in rr),*extra]):
                reason={'closed':True,'reason':'abundance','extra':extra}
        if reason:
            local_closed.append(int(h))
        if h in first:
            cuts[int(h)] = reason or collect(rr,Q,p,bb)
    additional = sorted(h for h,z in cuts.items() if z['closed'] and h not in local_closed)
    return {'pivot':s,'tail':tail,'domain':list(map(int,kids)),'tested':cuts,
            'local_closed':local_closed,'joint_only':additional,
            'remaining':sorted(set(map(int,kids))-set(local_closed)-set(additional)),
            'joint_calls':sum(not z.get('reason') for z in cuts.values()),
            'unpriced_remaining':sorted(set(map(int,list(kids)[len(first):]))-set(local_closed))}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fixed',action='store_true')
    args=ap.parse_args()
    print(json.dumps(run(args.fixed),indent=2))
