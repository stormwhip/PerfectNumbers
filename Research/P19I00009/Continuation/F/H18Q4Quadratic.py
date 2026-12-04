"""Try the h16 linear cofactor cut on h18 P2/Q4 wide free bands."""
import json,sys
from collections import Counter
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H18Low import run,P,Q
from H66Residual import free_projection,C
from H16SixQuadratic import wide
from PrimeFilter import accepts
from H66FreeLink import link


def check():
    d,env,free,ban,z=run(4,'data');assert z['free']==43 and z['interior']==z['named']==0
    for i,m in enumerate(env):
        w=C.carrier(d,i,m,budget=350000,early=False);assert w['complete'] and not w['open']
    stat,rem=free_projection(d,free,trial_limit=40000,floor=3);cuts=Counter();classes=Counter();ret=[]
    ts=d['ts'];pw=d['pw']
    for w in rem:
        if len(w)!=6:ret.append(w);classes['non_cube']+=1;continue
        v,e,p,u,s,q=w
        if p==u:
            if p in ban or not accepts(p) or any(C.R.C.sigma(p,e)%r==0 for r in ban):cuts['arithmetic']+=1;continue
            z=link(d,free,w,cap=2000)
            if z['closed']:cuts['link']+=1;continue
            classes['singleton']+=1;ret.append(w);continue
        if e!=2 or s!=prod(r[j] for r,j in zip(pw,v)):
            classes[f'height_{e}']+=1;ret.append(w);continue
        try:a=wide(d,free,w)
        except (AssertionError,ValueError):
            classes['weak_modulus']+=1;ret.append(w);continue
        if not any(b['count'] for b in a):cuts['linear_cofactor']+=1;continue
        ret.append(w);classes['nonzero_cofactor']+=1
    if '--export' in sys.argv:
        Path(__file__).with_name('H18Q4QuadraticBoxes.json').write_text(json.dumps(dict(free=free,ret=ret),separators=(',',':'))+'\n',encoding='ascii')
    return dict(scope=[12,18,P,2,Q,4],stats=stat,cuts=cuts,classes=classes,remaining=len(ret),closed=not ret)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];r=check();assert r['closed'] and r['cuts']=={'arithmetic':129,'linear_cofactor':92};print(json.dumps(r),flush=True)
