"""Standalone proof of a full finite Euler-multiplier window for (3,856).
Only compositeness witnesses or roots in F_q conditional on primality are needed.
No primality oracle, dependence on the claimed list of primes, or factor bank.
"""
from math import gcd,isqrt
from pathlib import Path
from collections import Counter
import argparse,json
H=Path(__file__).resolve().parent
X=3**856;B=10**2400;A=(3*X-1)//2;BANS=7*11*13*19*31

def req(v,msg):
    if not v:raise ValueError(msg)

def divisors(n):return [d for d in range(3,5101,2) if n%d==0]

def screen(m,s):
    q=2*m*3**s-1
    if gcd(m,BANS)>1:return 'banned',[]
    if A%q==0:return 'internal',[] # outside the E3 scope
    # Try inexpensive shared composite evidence; Fermat failure is a theorem.
    if any(q%p==0 for p in SMALL):return 'small',[]
    if pow(2,q-1,q)!=1:return 'fermat',[]
    orders=divisors(q-1); tested=[];openrows=[]
    # Assume q prime (otherwise there is no Euler row). A non-fixed ordinary
    # source has ord_q(r)>1 since h+1<5100<q, and o divides h+1 and q-1.
    # ord=q-1 need not be factored. Without assuming primitive/full length,
    # r^(o-1)<=r^h. Also v3(G(r,h))<=v3(h+1)<=7 for all such rows.
    # X*r^h*G(r,h)/3^v3 divides N; this does not pay q a second time.
    maxmass=isqrt(B*3**7//X)
    for o in orders:
        k=(q-1)//o;ps=[p for p in SMALL if p<=o and o%p==0];req(all(o%p for p in range(2,o+1) if p not in ps and all(p%d for d in range(2,isqrt(p)+1))),'order factors')
        if 3**(o-1)>maxmass:continue
        # Prove a subgroup generator of exact order o modulo the hypothetical prime.
        for g in range(2,1000):
            u=pow(g,k,q)
            if pow(u,o,q)==1 and all(pow(u,o//p,q)!=1 for p in ps):break
        else:return 'unresolved_generator',[(o,0)]
        req(q**(o-1)>maxmass,'nonleast lift may fit')
        r=1;tested.append(o)
        for j in range(1,o):
            r=(r*u)%q
            if gcd(j,o)!=1 or r%2==0 or r<=1 or gcd(r,3*BANS)!=1:continue
            if (r.bit_length()-1)*(o-1)>=maxmass.bit_length():continue
            if r**(o-1)<=maxmass:openrows.append((o,r))
    return ('order' if not openrows else 'open'),(openrows or tested)

SMALL=[p for p in range(2,5101) if all(p%d for d in range(2,isqrt(p)+1))]
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('--max-m',type=int,default=1001);args=ap.parse_args()
    counts=Counter();probes=[];failed=[]
    for m in range(1,args.max_m+1,2):
        if m%3==0:continue
        for s in range(680,857):
            kind,res=screen(m,s);counts[kind]+=1
            if kind=='order':probes.append([m,s,res])
            if kind.startswith('unresolved') or kind=='open':failed.append([m,s,kind,res])
    data={'max_m':args.max_m,'s':[680,856],'counts':dict(counts),'order_witnesses':probes,'remaining':failed}
    file=H/f'Multipliers{args.max_m}.json'
    if args.write:file.write_text(json.dumps(data,separators=(',',':'))+'\n')
    else:req(json.loads(file.read_bytes())==data,'multiplier packet mismatch')
    print('window',args.max_m,counts,'remaining',failed[:3],len(failed))
