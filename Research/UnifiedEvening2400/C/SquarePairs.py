"""Two disjoint pairs of target axes bound one internal square row's full supply."""
import sys,json
from math import gcd,prod
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Divisors import divisors
P=(19,7579985624053,3705121363,108501737266216818637411)
H=(222,18,22,10)
CAP=(222,17,21,9)

def roots(p,cap):
    a=2
    while pow(a,(p-1)//3,p)==1: a+=1
    r=pow(a,(p-1)//3,p); assert (r*r+r+1)%p==0
    rows=[(1,[0])]; s=p
    for k in range(1,cap+1):
        rows.append((s,[r,s-1-r])); assert (r*r+r+1)%s==0 and (2*r+1)%p
        r+=s*(-((r*r+r+1)//s)*pow(2*r+1,-1,p)%p); s*=p
    return rows

def run():
    rows=[roots(p,k) for p,k in zip(P,CAP)]; rr=[]
    for z,h in zip(P,H):
        n=(z**(h+1)-1)//(z-1)
        for p in P:
            while n%p==0: n//=p
        bounds=[]; hits=set(); tables=0
        for a,b in [(0,1),(2,3)]:
            last=CAP[a]+1; maxsmall=1
            for mb,rb in rows[b]:
                for i,(ma,ra) in enumerate(rows[a]):
                    s=ma*mb
                    if s**3<=n:
                        maxsmall=max(maxsmall,s);continue
                    if i<last:
                        for x,y in product(ra,rb):
                            r=x+ma*((y-x)*pow(ma,-1,mb)%mb)
                            ds=divisors(n,s,r); hits.update(ds); tables+=1
                        last=i
                    break
            bounds.append(maxsmall)
        # Include all positive divisors returned, even composite ones.
        bound=prod(bounds)
        for d in hits:
            v=d*d+d+1; J=1
            for p in P:
                while v%p==0: J*=p;v//=p
            bound=max(bound,J)
        rr.append(dict(z=z, tables=tables,hits=sorted(hits),pair_caps=bounds,J_upper=bound))
    assert max(row['J_upper'] for row in rr)**2 < 10**374
    return rr
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
