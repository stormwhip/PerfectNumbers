"""Replay all current keys. Use --record only to generate a new receipt."""
import json, sys
from pathlib import Path
from functools import cache
from math import gcd,isqrt,prod,lcm

H=Path(__file__).resolve().parent
FR=H.parents[1]/'Conserved2400'/'OpenFrontier.json'
M=5000
sieve=bytearray(b'\x01')*100001
sieve[0:2]=bytes(2)
for i in range(2,317):
    if sieve[i]:sieve[i*i::i]=bytes((100000-i*i)//i+1)
P=[i for i in range(2,100001) if sieve[i]]
@cache
def phi(p,d):
    return (p**d-1)//prod(phi(p,k) for k in range(1,d) if d%k==0)

def first(a,mod,lo): return lo+(a-lo)%mod

def ret(b,d,p,e):
    # b nonsquare, rough, gcd(b,p)=1; minimize m, relaxing primality.
    best=M;t=1
    for s in range(e+1):
        if 2*t-1>b: break
        if gcd(t,d)==1:
            u=first(pow(t,-1,d),d,1); u+=d*(u%2==0)
            lo=max(1,(100002+2*t-1)//(2*t)); hi=min(best-1,(b+1)//(2*t)); a=first(u,2*d,lo)
            if a<=hi:
                q0=2*t*a-1; q1=2*t*hi-1; k0=first(-b,2*t,(b+q1-1)//q1);k1=b//q0
                if len(range(a,hi+1,2*d)) <= (k1-k0)//(2*t)+1:
                    for m in range(a,hi+1,2*d):
                        if b%(2*t*m-1)==0:best=m;break
                else:
                    for k in range(k0,k1+1,2*t):
                        if b%k:continue
                        q=b//k;m=(q+1)//(2*t)
                        if 2*t*m==q+1 and a<=m<=hi and m%(2*d)==u%(2*d):best=min(best,m)
        t*=p
    return best

def run(p,e):
    A=(p**(e+1)-1)//(p-1); small={};rough=[]
    for d in range(2,e+2):
        if (e+1)%d:continue
        x=phi(p,d)
        for r in P:
            while x%r==0:small[r]=small.get(r,0)+1;x//=r
            if x==1:break
        if x>1:rough.append((x,d))
    assert A==prod(r**v for r,v in small.items())*prod(x for x,d in rough)
    assert all(gcd(x,y)==1 for i,(x,d) in enumerate(rough) for y,j in rough[:i]); assert e+1<100000
    named=prod(r for r,v in small.items() if v%2); bins=[]
    for x,d in rough:
        if isqrt(x)**2==x:continue
        a=first(1,2*d,P[-1]+1) # historical weaker threshold, for comparable old prices
        if x%4==3 and a%4!=3:a+=2*d
        bins.append((x,d,a))
    base=named*prod(a for x,d,a in bins);options=[base];old=[base];records=[]
    for r,v in small.items():
        if v%2 and r%4==1:
            m=(r+1)//2
            while m%p==0:m//=p
            price=max(base//r,lcm(named//r,m)); options.append(price);old.append(base//r);records.append(['named',r,m,price])
    for x,d,a in bins:
        if x%4==1:
            m=ret(x,d,p,e);price=max(base//a,m);options.append(price);old.append(base//a);records.append(['rough',d,m,price])
    h=min(options); prior=min(old);lower=p**e*A*h
    return dict(p=p,e=e,old=prior,new=h,base=base,euler=records,old_floor=len(str(p**e*A*prior))-1,new_floor=len(str(lower))-1,closed=lower>10**2400)

def main():
    assert __debug__; data=json.loads(FR.read_bytes()); keys=sorted(tuple(map(int,k.split(','))) for k in data['KeyToShards']); assert len(keys)==44
    rows=[run(*k) for k in keys]; obj={'cap':M,'rows':rows}; f=H/'Scan.json'
    if '--record' in sys.argv:f.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')
    else:assert json.loads(f.read_bytes())==obj
    print('keys',len(rows),'strict gains',sum(r['new']>r['old'] for r in rows),'floor gains',sum(r['new_floor']>r['old_floor'] for r in rows),'closures',sum(r['closed'] for r in rows))
if __name__=='__main__': main()
