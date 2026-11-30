"""Independent ordered smallest ordinary base bounds for 7:906 with 3 absent."""
import json
from functools import cache
from math import prod
from fractions import Fraction as F
from FifthCheck import factor,sig,prime,A,H
X=7**906;B=10**2400
ps=[p for p in range(5,10000,2) if p not in (7,19) and prime(p)]
@cache
def upper(fixed,lo):
    xs=dict(fixed);x=X*prod(p**e for p,e in fixed);free=[p for p in ps if p>lo and p not in xs];u=F(7,6)*prod(F(sig(p,h),p**h) for p,h in fixed)
    assert free
    for i,p in enumerate(free):
        # For k additional primes in sorted order, cheapest legal multiset gives the
        # SINGLE exponent 1 to the largest of the k smallest eligible primes.
        x*=p*p
        if x>B*p:return u
        u*=F(p,p-1)
    raise AssertionError('unbounded tail')

def main(own=False,three=False):
    assert upper((),73)<2;stats=[0,0,0];labels=set()
    def walk(r,n,rows,forced):
        stats[0]+=1;labels.update(set(rows)|forced);pos={q for q in forced if q%4==1} if own and 1 not in rows.values() else set();cap=(10**55 if 1 in rows.values() else 10**65) if own else 10**(220 if three else 160)
        price=prod(factor(p,h) for p,h in rows.items())*prod(factor(q,2) for q in forced)*min([F(1)]+[factor(q,1)/factor(q,2) for q in pos]);raw=prod(q**h for q,h in rows.items())*prod(forced)**2
        ab=F(sig(7,906),X)*prod(F(sig(q,h),q**h) for q,h in rows.items())*prod(F(sig(q,2),q*q) for q in forced)*min([F(1)]+[F(q*(q+1),sig(q,2)) for q in pos]);sets=set(rows)|forced
        if n is True:
            assert (price>cap and (own or raw>cap)) or sets&({19} if three else {3,19}) or min(sets)<r or ab>2 or not forced and upper(tuple(sorted(rows.items())),r)<2;return
        if 'second' in n:
            assert own and not forced and rows=={13:1} and r==13 and upper(((13,1),),107)<2;vs={p for p in ps if 13<p<=107};assert vs==set(map(int,n['second']));stats[2]+=1
            for p in vs:walk(r,n['second'][str(p)],rows,{p})
            return
        p,h=n['p'],n['stop'];assert p in forced and h%2==0 and h>=2 and price*p**(h-2)>cap*(h+1)**2 and (own or raw*p**(h-2)>cap);stats[1]+=1
        ds=set(range(2,h,2))|({1} if p in pos else set());assert set(map(int,n['row']))==ds
        for j in ds:
            vs,ch=n['row'][str(j)];assert all(v!=7 and prime(v) and A%v and sig(p,j)%v==0 for v in vs)
            if j==1:assert (p+1)%7**116
            walk(r,ch,{**rows,p:j},(forced|set(vs))-set(rows)-{p})
    roots=[3] if three else [p for p in ps if p<=73];assert three or len(roots)==17
    for r in roots:walk(r,json.loads((H/f"Ord{'Own65' if own else 'net220' if three else 'net160'}-{r}.json").read_bytes()),{}, {r})
    if not own:assert all((q+1)%7**(116 if three else 5) and (q*q+q+1)%7**5 for q in labels)
    print('mode,minimum roots,nodes/splits/free-base transitions,labels',own,len(roots),stats,len(labels))
    if not own:
        Y=7**(116 if three else 241);limit=B//(X*A*(2*Y-1));assert 2*10**(220 if three else 160)>10**111*7**(129 if three else 58) and Y>10**(69 if three else 97)*7**8;ct=0
        for p in labels:
            v=p*p
            while v<=limit:
                u=(p*v-1)//(p-1);j=0
                while u%7==0:u//=7;j+=1
                assert j<=8;w=(-u)%Y or Y;ct+=1
                if w<10**(69 if three else 97)*7**j and u%w==0:
                    q=u//w;assert q%4!=1 or q<2*Y-1 or (q+1)%Y
                v*=p*p
        print('reject q-emitter overlap',ct);assert (ct>=529411 if three else ct==297471)
if __name__=='__main__':
    import sys
    assert __debug__
    if '--three' in sys.argv:main(three=True)
    else:main();main(True)
