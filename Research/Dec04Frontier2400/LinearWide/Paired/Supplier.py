"""Small-multiplier lower frontier, using the unique EXTERIOR Euler supplier order and cost."""
import argparse,sys,json
from pathlib import Path
from math import gcd,isqrt
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from NetGrid import P,S,X,A,C,B,Y,D,T
from Band import baseline
from NetBudget import large_cost,valuation
PS=tuple(n for n in range(3,5100,2) if all(n%p for p in range(3,isqrt(n)+1,2)))

@cache
def state(q):
    # Returns surviving supplier classes. q is only assumed prime for a necessary
    # condition: pseudoprimes may survive. Interior r|Z has r^h <= B/(X q),
    # r>=5e12; external r^h <= B/(XDq). For r=q mod q it plainly cannot emit q.
    ell=next((d for d in PS if (q-1)%d==0),None)
    if ell is None:return ()
    h=ell-1
    slots=[]
    if X*q*(5*10**12)**h<=B:slots.append('internal')
    if X*D*q*(T+1)**h<=B:slots.append('large')
    if X*D*q*3**h<=B:slots.append('small')
    return tuple(slots)

def check(K,limit=150001,detailed=False,Ksmall=None):
    from NetGrid import project
    old={tuple(t) for t in project(K,rebated=True)['large_exterior']};stats={};tot=0;rows=[]
    lhs=X**40*D**5*Y**78*10**(40*K);rhs=B**40*2**474;m,live=baseline();base=set(live)|{(i,0) for i in range(269)}|{(0,j) for j in range(102)}
    maxM=1
    while lhs*(2*limit)**40>rhs*maxM**38:maxM*=2
    for i,j in sorted(base-old):
        M=P**i*S**j
        if M>=maxM:continue
        first=2*M-1;end=2*M*limit-1
        if lhs*end**40<=rhs*M**78:continue
        flags=[];checks=0;survivors=0
        for k in range(1,limit+1,2):
            q=2*M*k-1
            if lhs*q**40>rhs*M**78:break
            if q<=10**8 or gcd(k,7*11*19*P*S)!=1 or any(q%p==0 for p in PS[:90]) or pow(2,q-1,q)!=1:continue
            checks+=1;loc=state(q)
            if detailed and loc:
                from EmitterOrder import scan
                loc=scan(q,M,Ksmall)
            if loc:survivors+=1;break
            flags.append(k)
        if not survivors:
            rows.append([i,j,checks,flags]);tot+=len(flags)
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('K',type=int,default=140,nargs='?');p.add_argument('--limit',type=int,default=150001);p.add_argument('--detailed',action='store_true');p.add_argument('--small',type=int);p.add_argument('--compare',type=Path);a=p.parse_args();rows=check(a.K,a.limit,a.detailed,a.small)
    if a.compare and rows!=json.loads(a.compare.read_bytes()):raise ValueError('supplier receipt mismatch')
    print('PASS unique exterior Euler supplier lower frontier',rows,flush=True)
