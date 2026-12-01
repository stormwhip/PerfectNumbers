"""Conditional outside ordinary emitter replay at (31,7); exact arithmetic only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ProbeExteriorPaid import *
from VerifyQ12RoughPlus import LIMITS
from VerifyQ12Mass import CUT
from subprocess import run
from concurrent.futures import ThreadPoolExecutor
from time import time
from math import gcd


def scan(a,j,u,scanner,workers,bounded):
    M=2*19**a*q**j;chunks=[(l,min(l+249999,u)) for l in range(1,u+1,250000)]
    assert chunks[0][0]==1 and chunks[-1][1]==u and all(b+1==c for (_,b),(c,_) in zip(chunks,chunks[1:]))
    def one(v):
        l,h=v;sec=min(1200,int(CUT-time())-3) if bounded else 1200
        if sec<1:raise RuntimeError('Beijing cutoff')
        s=run([scanner,str(l),str(h),'1000000',str(sec)],input=f'{M}\n',text=True,capture_output=True,timeout=sec,check=True).stdout.splitlines()
        p=s[-1].split();assert p[:3]==['PASS',str(l),str(h)] and len(p)==6
        n,f,k=map(int,p[3:]);v=list(map(int,s[:-1]));assert n>=f>=k==len(v)
        assert v==sorted(set(v)) and all(l<=t<=h and t%2 and t%19 for t in v)
        assert n==sum(1 for t in range(l+(l%2==0),h+1,2) if t%19)
        return v,Counter(eligible=n,small_divisor=n-f,Fermat_failure=f-k,Fermat_pass=k)
    with ThreadPoolExecutor(max_workers=workers) as e:
        rr=list(e.map(one,chunks))
    return [t for v,s in rr for t in v],sum((s for v,s in rr),Counter())


def prime_divs(n):
    return {p for p,e in fac(n)}


def possible_emitters(pi,L0,U,R):
    """Enumerate possible prime r (with r<π), not merely heights; no primality assumption."""
    out=[];pool={}
    for h in range(2,U.bit_length()+1,2):
        l=max(3,root(L0,h)+1);u=root(U,h)
        if l>u:continue
        assert 1<l<=u<pi
        d=gcd(h+1,pi-1)
        if d==1:continue
        if d not in pool:
            ff=prime_divs(d);assert all(pc.prime64(p) for p in ff)
            for z in range(2,1000):
                if gcd(z,pi)!=1:return []
                s=pow(z,(pi-1)//d,pi)
                if pow(s,d,pi)!=1:return []
                if any(pow(s,d//p,pi)==1 for p in ff):continue
                rr={pow(s,i,pi) for i in range(1,d)}
                assert len(rr)==d-1 and 1 not in rr
                pool[d]=rr;break
            else:raise AssertionError(('bounded root generator exhausted',d))
        for r in pool[d]:
            if l<=r<=u and r%2 and gcd(r,19*q*Z)==1 and (r**(h+1)-1)//(r-1)%pi==0:
                out.append((r,h))
    return out


def one(a,j,R,t):
    m=19**a*q**j;pi=2*m*t-1;assert pow(2,pi-1,pi)==1
    ff=fac(t);assert prod(z**e for z,e in ff)==t and all(pc.prime64(z) for z,e in ff)
    T=prod(z**(e+e%2) for z,e in ff);quot=B//(X*Z*R*pi)
    U=quot//T;L0=(2*pi)//3
    for z,e in ff:
        strip=z**(e+e%2);lim=quot//(T//strip);s=strip;h=e+e%2
        while s<=lim:
            assert (s*z-1)//(z-1)%pi,('potential overlapping emitter',t,z,h)
            s*=z*z;h+=2
    if U<=L0:return False
    res=possible_emitters(pi,L0,U,R)
    assert not res,('potential disjoint emitter',t,res)
    print('PASS exact disjoint emitter root enumeration',t,flush=True)
    return True

if __name__=='__main__':
    assert __debug__ and isqrt(Z)**2!=Z
    import argparse
    P=argparse.ArgumentParser();P.add_argument('--workers',type=int,default=1);P.add_argument('--scanner',required=True);P.add_argument('--run-bound',action='store_true');P.add_argument('--level',type=int,default=31);z=P.parse_args();assert 1<=z.workers<=3
    a,j=z.level,7;assert a in (30,31)
    R=LIMITS[14]+1;u=ecap(a,j,R);assert u=={30:19441030,31:1023212}[a]<R<q
    v,stats=scan(a,j,u,str(Path(z.scanner).resolve()),z.workers,z.run_bound)
    print('PASS exterior candidate enumeration',dict(stats),flush=True)
    rc=sum(one(a,j,R,t) for t in v)
    print('PASS exterior ordinary emitter only',(a,j),'exact full roots required for',rc,'multiplier rows.',flush=True)
