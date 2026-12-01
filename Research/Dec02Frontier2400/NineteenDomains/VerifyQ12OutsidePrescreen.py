"""Exact overlap-prescreen replay; all scope remains outside ordinary emitters."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyQ12ExteriorOverlap import *

if __name__=='__main__':
    assert __debug__ and isqrt(Z)**2!=Z
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--scanner',required=True);p.add_argument('--workers',type=int,default=2);p.add_argument('--level',type=int,required=True,choices=(25,26,27,28));p.add_argument('--run-bound',action='store_true');p.add_argument('--part',type=int,nargs=2);z=p.parse_args();assert 1<=z.workers<=4
    a,j=z.level,7;R=LIMITS[14]+1;M=2*19**a*q**j
    u=cap(a,j,R);assert 1<=u<ecap(a,j,R)<R<q and u<2_000_000_000
    C=B//(X*Z*R*(M-1)**2)+1;assert C<10**29
    l,h=z.part or (1,u);assert 1<=l<=h<=u
    step=2000000;chunks=[(s,min(s+step-1,h)) for s in range(l,h+1,step)]
    assert chunks[0][0]==l and chunks[-1][1]==h and all(b+1==c for (_,b),(c,_) in zip(chunks,chunks[1:]))
    path=str(Path(z.scanner).resolve())
    def one(row):
        a0,b0=row;sec=min(1200,int(CUT-time())-4) if z.run_bound else 1200
        if sec<1:raise RuntimeError('Beijing cutoff')
        s=run([path,str(a0),str(b0),'1000000',str(sec)],input=f'{M}\n{C}\n',capture_output=True,timeout=sec,text=True,check=True).stdout.splitlines()
        y=s[-1].split();assert y[:3]==['PASS',str(a0),str(b0)] and len(y)==8
        el,di,pr,fe,v=map(int,y[3:]);rr=list(map(int,s[:-1]));assert len(rr)==v and el==di+pr+fe+v and rr==sorted(set(rr))
        p0=a0+(a0%2==0);p19=p0+2*(-p0*10%19)
        assert el==max(0,(b0-p0)//2+1)-max(0,(b0-p19)//38+1)
        for t in rr:assert a0<=t<=b0 and t%2 and t%19
        return rr,Counter(eligible=el,divisor=di,prescreen=pr,Fermat=fe,Fermat_pass=v)
    print('exact exterior cap with factor-cost prescreen',(a,j),u,'C',C,flush=True)
    with ThreadPoolExecutor(max_workers=z.workers) as e:rows=list(e.map(one,chunks))
    print('PASS exact scanner',(a,j),l,h,dict(sum((s for _,s in rows),Counter())),flush=True)
    n=0
    for v,_ in rows:
        for t in v:
            if z.run_bound and time()>CUT-2:raise RuntimeError('07:20 Beijing cutoff')
            assert pow(2,M*t-2,M*t-1)==1
            n+=exact_row(a,j,R,t,M)
    print('PASS complete exterior only' if (l,h)==(1,u) else 'PASS partial range only',(a,j),l,h,'disjoint root rows',n,flush=True)
