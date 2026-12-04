"""Cold h16 P6 quadratic linkage by a linear residue modulo P."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H16Six import run
from H66Residual import free_projection
from H66FreeLink import link
from PrimeFilter import accepts


def fs(n,m,a,b):
    """Sum floor((a*i+b)/m), 0<=i<n via the Euclidean algorithm."""
    z=0
    while True:
        aq,a=divmod(a,m);bq,b=divmod(b,m);z+=aq*n*(n-1)//2+bq*n
        y=a*n+b
        if y<m:return z
        n,b=divmod(y,m);a,m=m,a


def wide(d,free,w):
    v,e,l,u,s,q0=w;assert e==2 and l<u
    ts=d['ts'];pw=d['pw'];H=prod(r[k] for r,k in zip(pw,v));assert s==H and (l*l+l+1)%H==0
    n=1+(u-l)//s;z0=(l*l+l+1)//H;a0=2*l+1;cuts=[]
    for ids,oth,j,k,lo,hi in free:
        if oth!=(v[0],*v[2:]) or not j<=v[1]<k:continue
        qlo=max(lo,q0);cmax=((u*u+u+1)//H)//qlo
        # q|sigma and q is disjoint from the fixed targets, so q*c=Z.
        # Any q+1 receiver h>=1 gives q=-1 modulo that prime. For a
        # prime also dividing H, Z(l+H*t)=z0+(2*l+1)t mod that prime.
        p=max(p for p,a,b in zip(ts,v,ids) if a and b);assert cmax<p
        a,b=-a0,-z0
        # Count residues in [0,cmax]; includes 0 as a relaxation.
        count=fs(n,p,a,b)-fs(n,p,a,b-cmax-1)
        assert 0<=count<=n
        cuts.append(dict(p=p,indices=n,cofactor_upper=cmax,count=count))
    assert cuts
    return cuts


def check():
    assert __debug__
    assert all(fs(n,m,a,b)==sum((a*i+b)//m for i in range(n)) for n in range(12) for m in range(1,10) for a in range(-9,10) for b in range(-9,10))
    d,_,free,z=run(True);assert z['interior']==z['named']==0 and z['free']==6
    assert len(z['carriers'])==2 and all(c['complete'] and not c['open'] for c in z['carriers'])
    s,rem=free_projection(d,free,trial_limit=10000,floor=3);held=[];cuts={};wides=[]
    for w in rem:
        assert len(w)==6
        if w[2]!=w[3]:
            records=wide(d,free,w);wides+=records
            if any(x['count'] for x in records):held.append(w)
            continue
        if not accepts(w[2]):cuts['composite_r']=cuts.get('composite_r',0)+1;continue
        v=link(d,free,w,cap=3500)
        if v['closed']:cuts['link']=cuts.get('link',0)+1
        else:held.append(w)
    assert cuts=={'composite_r':348,'link':4} and len(wides)==8
    return dict(scope=z['scope'],free_before=6,carrier=z['carriers'],stats=s,cuts=cuts,wide_cuts=wides,remaining=len(held),closed=not held)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
