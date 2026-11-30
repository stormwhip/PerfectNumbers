"""Check exterior-emitter complement repayment independently; price() is inherited PR19.
No imports from Conserved F/B. Modulus, cap loop, positive-representative recurrence,
and enumeration of q filters differ from the candidate verifier.
"""
from math import gcd, isqrt
from collections import Counter
from pathlib import Path
import sys,json,gzip
V=Path(__file__).resolve().parents[2]/'JointFrontier2400/Agents/V'
sys.path.insert(0,str(V));from AuditE3 import price
B=10**2400; X=3**856; A=(3*X-1)//2; M=3**200; TMIN=2*3**759-1

def main():
    L=int(sys.argv[1]) if len(sys.argv)>1 else 1000000
    edges=json.load(gzip.open(V.parent/'C/Dual1000000.json.gz' if L==1000000 else Path(__file__).resolve().parent.parent/'B'/f'Network{L}.json.gz'));raw=Counter()
    for _,t,d in edges:raw[t]+=d
    tier='--tier' in sys.argv
    if tier:
        for t in (240813217,217081,17347717):raw[t]+=320
    room=B//(X*TMIN); pairs=0
    for t,d in raw.items():
        threshold=2**((d+31)//32);assert threshold<M
        # Least *positive* residue of w (since q=-1 mod M) by adding each odd/even pair.
        t2=t*t; hpow=1; u=(t+t2)%M; z=M-1
        while hpow*t2<=room:
            hpow*=t2;z=(z-u)%M;u=t2*u%M
            assert (z or M)>=threshold;pairs+=1
    if L==1000000:tab,_=price(L)
    else:
        from NetworkCheck import rebuild
        tab=rebuild(L,tier)
    good=[];short=[]
    ps=[p for p in range(2,601) if all(p%d for d in range(2,isqrt(p)+1))]
    for s in range(759,857):
        m=1
        while gcd(m,3*7*11*13*19*31)!=1 or any((2*m*pow(3,s,p)-1)%p==0 for p in ps):m+=2
        q=2*m*3**s-1; k=856-s
        weight=min(2*X*tab[k-i]*max(A*17140000000002,514200000000002**(2*i)) for i in range(k+1));bound=(isqrt(3*B//weight)+1)//(2*3**s)
        if weight*q*q>3*B:good.append(s)
        elif bound<100000:
            qs=[2*m*3**s-1 for m in range(1,bound+1,2) if gcd(m,3*7*11*13*19*31)==1]
            if all(pow(2,q-1,q)!=1 for q in qs):good.append(s);short.append((s,bound,len(qs)))
    print('endpoints, bounded-even-exponents, closed exterior only:',len(raw),pairs,good)
    print('exhaustive short windows s,bound,eligible count',short)
    if tier:
        s=779; y=3**s;k=856-s;base=min(X*tab[k-i]*max(A*17140000000002,514200000000002**(2*i)) for i in range(k+1));H=(isqrt(3*B//(2*base))+1)//(2*y);assert H==943954;refund=1<<((max(raw.values())+31)//32)
        flags=bytearray([1])*(H+1)
        for p in (2,3,7,11,13,19,31):flags[::p]=bytes(len(flags[::p]))
        from AuditE3 import sieve
        for p in sieve(10**6):
            if p<5:continue
            r=pow(2*y,-1,p);flags[r::p]=bytes(len(flags[r::p]))
        passed=orbits=0
        for m in range(1,H+1,2):
            if not flags[m]:continue
            q=2*y*m-1;room=B*refund//(base*q);assert q**4>room and 5**2000>room
            os=[o for o in range(5,2001,2) if o%3 and (q-1)%o==0 and 5**(o-1)<=room]
            if not os or pow(2,q-1,q)!=1:continue
            passed+=1
            for o in os:
                for g in range(2,2000):
                    x=pow(g,(q-1)//o,q);orb={pow(x,i,q) for i in range(o)}
                    if len(orb)==o and pow(x,o,q)==1:break
                else:raise AssertionError('no generator')
                # even/suborder representatives may be harmlessly included if they are too large.
                for i in range(1,o):
                    if gcd(i,o)>1:continue
                    r=pow(x,i,q)
                    if r>4 and r%2 and r**(o-1)<=room:assert (7*11*13*19*31)%r==0 or A%r==0 or ((r**o-1)//(r-1))%q!=0
                orbits+=1
        print('exterior 779 tier full groups',H,passed,orbits,flush=True);assert (passed,orbits)==(579,1468)
    if L==1000000:assert (len(raw),pairs,good)==(19598,2262306,list(range(759,764))) and short==[(763,64,13)]
    if L==2000000:assert (len(raw),pairs,good)==(29638,3172936,list(range(759,767)))
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    main()
