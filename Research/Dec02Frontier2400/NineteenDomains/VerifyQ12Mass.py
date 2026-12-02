"""Exact Euler multiplier mass + geometric roots; extends j=10 without factoring."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Q12MultiplierMass import *
from Q12External import ext
from collections import Counter
from subprocess import run
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
CUT=datetime(2026,12,2,7,20,tzinfo=timezone(timedelta(hours=8))).timestamp()

# Complete scope. A larger observed cap fails, never truncates.
caps={
  24:{(2,4):(18,6)},23:{(2,4):(360,39)},22:{(2,4):(6858,249)},
  21:{(2,4):(130320,1573)},20:{(2,4):(2476098,9910)},19:{(2,4):(47045880,62420)},
  18:{(2,4):(893871738,393139)},17:{(2,2):(6,3),(2,4):(16983563040,2476098)},
  16:{(2,2):(119,17),(2,4):(322687697778,15595130)},
}


def root_cut(pi,h,c,lohi):
    assert h in (5,7) and pi%(2*h)==1
    for x in range(2,1000):
        if gcd(x,pi)!=1:return
        g=pow(x,(pi-1)//h,pi)
        if g==1:continue
        if pow(g,h,pi)!=1:return
        r={pow(g,i,pi) for i in range(1,h)}
        assert len(r)==h-1 and 1 not in r and all(pow(t,h,pi)==1 for t in r)
        if lohi:
            lo,hi=lohi;assert 1<lo<=hi<pi
            assert not any(lo<=z<=hi and Z%z**c==0 for z in r),('possible emitter',pi,h,c)
        return
    raise AssertionError('unresolved subgroup generator')


def python_survivors(a,j,m,u,h):
    pp=L.prime_list(100000);rem=[];ct=Counter()
    root=next(t for t in range(1,2*h,2) if (m*t-1)%h==0)
    classes=[(p,pow(2*m,-1,p)) for p in pp if (2*m)%p]
    for t in range(root,u+1,2*h):
        if t%19==0:continue
        ct['eligible']+=1
        if any(t%p==i for p,i in classes):ct['divisor']+=1;continue
        pi=2*m*t-1
        if pow(2,pi-1,pi)!=1:ct['Fermat']+=1;continue
        rem.append(t)
    ct['passed_to_roots']=len(rem)
    return rem,ct


def fast_survivors(a,j,m,u,h,tool,workers,bounded):
    assert h==7 and m>10**6 and q>u
    M=2*m;r=next(t for t in range(1,14,2) if (m*t-1)%7==0)
    step=4000000;rs=[(l,min(u,l+step-1)) for l in range(1,u+1,step)];assert rs[0][0]==1 and rs[-1][1]==u
    assert all(A+1==b for (_,A),(b,_) in zip(rs,rs[1:]))
    def one(X):
        lo,hi=X
        if bounded:
            import time
            sec=min(1800,int(CUT-time.time())-4)
        else:sec=1800
        if sec<1:raise RuntimeError('Beijing cutoff')
        out=run([tool,str(lo),str(hi),str(r),'1000000',str(sec)],input=f'{M}\n',text=True,capture_output=True,timeout=sec,check=True).stdout.strip().splitlines()
        row=out[-1].split();v=list(map(int,out[:-1]));assert row[:3]==['PASS',str(lo),str(hi)] and len(row)==6
        e,f,n=map(int,row[3:]);assert e>=f>=n==len(v) and v==sorted(set(v))
        first=lo+(r-lo)%14;t=first+14*(-first*pow(14,-1,19)%19)
        assert e==max(0,(hi-first)//14+1)-max(0,(hi-t)//266+1)
        for x in v:assert lo<=x<=hi and x%14==r and x%19 and pow(2,M*x-2,M*x-1)==1
        return v,Counter(eligible=e,divisor=e-f,Fermat=f-n,passed_to_roots=n)
    with ThreadPoolExecutor(max_workers=workers) as e:out=list(e.map(one,rs))
    return [j for v,_ in out for j in v],sum((x for _,x in out),Counter())


def close(a,tool=None,workers=1,bounded=False):
    if not __debug__:raise SystemExit("Assertions must be enabled")
    j=10;rough=R25+1;rows=domain(a,j,rough)
    assert set(row[:2] for row in rows)==set(caps[a]) and len(rows)==len(caps[a])
    ret={};m=19**a*q**j
    assert ext(a,j,1) and isqrt(Z)**2!=Z
    for k,c,l,h in rows:
        old,u=caps[a][k,c];assert q>rough>old>=u>=1 and 2*m-1>h
        assert maxmult(a,j,k,c,l,h,rough)==old
        assert mass_max(a,j,k,c,l,h,rough,old)==u
        assert mass_bounds(a,j,k,c,l,h,u,rough) and not mass_bounds(a,j,k,c,l,h,u+1,rough)
        d=k+c+1;assert d in (5,7) and 2*m-1>d
        if tool and d==7 and u>=100000:t,S=fast_survivors(a,j,m,u,d,tool,workers,bounded)
        else:t,S=python_survivors(a,j,m,u,d)
        for x in t:
            pi=2*m*x-1;root_cut(pi,d,c,mass_bounds(a,j,k,c,l,h,x,rough))
        ret[k,c]=(u,dict(S));print('PASS paid multiplier level',(a,j),'k,c',(k,c),'bound',u,'counts',dict(S),flush=True)
    return ret


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--min-a',type=int,default=19);p.add_argument('--max-a',type=int,default=24);p.add_argument('--scanner');p.add_argument('--workers',type=int,default=1);p.add_argument('--run-bound',action='store_true')
    a=p.parse_args();assert min(caps)<=a.min_a<=a.max_a<=max(caps) and 1<=a.workers<=4
    b=str(Path(a.scanner).resolve()) if a.scanner else None
    for v in range(a.max_a,a.min_a-1,-1):close(v,b,a.workers,a.run_bound)
    raw=set(map(tuple,load(HERE/'JointLevelsLarge.json')['remaining']));base={(25,10)};new={(a0,10) for a0 in range(a.min_a,a.max_a+1)}
    assert base|new<=raw;remaining=raw-base-new
    print('PASS paid q12 scope',sorted(new),'excludes',222-len(remaining),'total with frozen+trillion layers;',len(remaining),'remaining',flush=True)

if __name__=='__main__':main()
