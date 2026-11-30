"""Independent replay of conserved 3:856 transfer certificates. Reads edge hints only.
Differs in marginal rounding, nonsupplier guard, integer horizon and order search.
All absence claims conditional on the PR19 E3 hypotheses and inherited R,R+.
"""
from pathlib import Path
import json,gzip,sys
from collections import Counter
from math import gcd,isqrt,prod
from itertools import accumulate
from FifthCheck import prime
H=Path(__file__).resolve().parent.parent/'B'; F=7*11*13*19*31; B=10**2400; X=3**856; W=3*X; A=(W-1)//2; R=17140000000002; Z=514200000000002

def rebuild(L,tier=False):
    pay=Counter();recv=Counter();seen=set()
    for p,t,v in json.load(gzip.open(H/f'Network{L}.json.gz')):
        assert type(v)==int and v>0 and (p,t) not in seen;seen.add((p,t))
        assert (p*p+p+1)%t==0 and gcd(p*p+p+1,F)==1
        pay[t]+=v;recv[p]+=v
    K=L*L;units=[K]*856
    for t in pay.keys()|recv.keys():
        assert t%3==1 and prime(t) and A%t and t<2*3**759-1 and F%t
        # Each legal nonsupplying row whose power is below its debit would violate conservation.
        h=2
        while t**(32*h)<(1<<pay[t]):
            assert (h+1)%3==0 or gcd((t**(h+1)-1)//(t-1),F)>1;h+=2
        if t>L and gcd(t*t+t+1,F)==1:assert K**32*(1<<pay[t])<=t**64*(1<<recv[t])
    second={}
    if tier:
        for u,q in [(97,240813217),(103,217081),(127,17347717)]:
            assert q%3==1 and prime(q) and A%q and F%q and (u**6+u**3+1)%q==0
            d=pay[q]+320;assert 1<<d<=q**128 and (gcd(q*q+q+1,F)>1 or q>L and K**32*(1<<d)<=q**64);second[u]=10
    sieve=bytearray([1])*(L+1)
    for p in range(2,isqrt(L)+1):
        if sieve[p]:sieve[p*p::p]=bytes((L-p*p)//p+1)
    for p in range(7,L+1,6):
        if not sieve[p] or F%p==0:continue
        exp=2;prev=0
        while p**(exp-prev)<K and gcd((p**(exp+1)-1)//(p-1),F)==1:
            if prev:units.append(min(K,p**(exp-prev)<<(second.get(p,0) if prev==2 else 0)))
            else:
                n=p**64<<recv[p];den=1<<pay[p];lo=0;hi=K+1
                while lo+1<hi:
                    md=(hi+lo)//2
                    if md**32*den<=n:lo=md
                    else:hi=md
                assert lo>0;units.append(lo)
            prev,exp=exp,3*exp+2
    print('transfer edges',len(seen),'out endpoints',len(pay));return [1,*accumulate(sorted(units)[:856],int.__mul__)]

def check(s,H,tab):
    k=856-s;y=3**s
    def possible(m):
        q=2*m*y-1
        for i in range(k+1):
            w=Z**(2*i);u=X*q*tab[k-i]
            if u*max(A*R,w)<=B and u*q*w*2<=3*B and u*q*y*max(A,w)<=B*max(W,q)*(W//y+4):return True
        return False
    assert (not H or possible(H)) and not possible(H+1)
    scanned=0;orders=0
    sieve=bytearray([1])*(H+1)
    for p in range(5,min(250000,H+10),2):
        if not prime(p):continue
        start=pow(2*y,-1,p);sieve[start::p]=bytes(len(sieve[start::p]))
    for m in range(1,H+1,2):
        if not sieve[m] or gcd(m,3*F)>1:continue
        q=2*m*y-1;room=B//(X*q*tab[k]);o=5;allowed=[]
        while R**(o-1)<=room:
            if o%3 and (q-1)%o==0:allowed.append(o)
            o+=2
        if not allowed or pow(2,q-1,q)!=1:continue
        scanned+=1
        for o in allowed:
            assert q**(o-1)>room
            for g in range(2,10000):
                v=pow(g,(q-1)//o,q); orbit={pow(v,j,q) for j in range(o)}
                if len(orbit)==o and pow(v,o,q)==1:break
            else:raise AssertionError('no cyclic witness')
            assert all(A%r or r<R or r**(o-1)>room for r in orbit if r>1);orders+=1
    print('s,H,Fermat survivors with eligible order,orders:',s,H,scanned,orders)
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    L=int(sys.argv[1]) if len(sys.argv)>1 else 2000000;tab=rebuild(L,'--tier' in sys.argv)
    cases={5000003:[*((s,0) for s in range(759,774)),(774,484)],2000000:[(759,0),(760,0),(761,7525)],5000001:[(762,9950)],2000001:[*((s,0) for s in range(759,770)),(770,3),(771,813598)]}
    for s,h in ([(775,4400956)] if '--tier' in sys.argv else cases[L]):check(s,h,tab)
