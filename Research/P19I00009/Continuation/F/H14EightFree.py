"""h14 P8/Q2 typed roles and general cofactor sieve."""
import json,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H14Eight import ready,price,P,Q
from H66Residual import free_projection,C
from H66FreeLink import link
from PrimeFilter import accepts
from QuadraticLink import sieve


def check():
    p,r,a,h=ready();assert 2 in a['spectrum']
    d,env,free,ban,z=price({**r,Q:2},h,'data');assert z['interior']==z['named']==0
    print(json.dumps(dict(stage='typed',**z)),flush=True)
    carri=[]
    for i,m in enumerate(env):
        if not m:continue
        w=C.carrier(d,i,m,budget=350000,early=False);w['remaining']=len(w['remaining']);carri.append(w);print(json.dumps(dict(stage='carrier',**w)),flush=True)
    stat,rem=free_projection(d,free,trial_limit=60000,floor=3);ct=Counter();open_=Counter();held=[]
    for w in rem:
        if len(w)!=6:open_['shape']+=1;held.append(w);continue
        v,e,l,u,s,q=w
        if l!=u:
            if not sieve(d,free,w):ct['linear_cofactor']+=1;continue
            open_[f'wide_{e}']+=1;held.append(w);continue
        if l in ban or not accepts(l) or any(C.R.C.sigma(l,e)%p==0 for p in ban):ct['arithmetic']+=1;continue
        if link(d,free,w,cap=5000)['closed']:ct['link']+=1;continue
        open_['singleton']+=1;held.append(w)
    if '--export' in sys.argv:
        Path(__file__).with_name('H14EightFreeBoxes.json').write_text(json.dumps(dict(free=free,held=held),separators=(',',':'))+'\n',encoding='ascii')
    assert len(held)==sum(open_.values())
    return dict(scope=[12,14,P,8,Q,2],typed=z,carriers=carri,stats=stat,cuts=ct,remaining=open_,closed=not open_ and all(w['complete'] and not w['open'] for w in carri))

if __name__=='__main__':print(json.dumps(check()),flush=True)
