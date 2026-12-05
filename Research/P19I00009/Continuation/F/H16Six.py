"""Bounded h16 P6 typed role separation with exact available factor hints."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H16 import setup,P,F,G,R,E,O
from Roles import known,T,S,V
from H54Tight import cost,accepts
import Carrier as C


def run(return_data=False):
    p,s,_,_=setup();assert 6 in s['spectrum'];rows={**p,P:6};X,o,d=E.state(rows)
    h=12923;assert O.owner_registry()(h) and R.C.sigma(P,6)%h==0
    n=known(rows,d,(*F,*G,h));t=(T,S,P)
    old,flt=V.cost,V.fermat;V.cost,V.fermat=cost,accepts
    try:w=C.output(rows,t,n)
    finally:V.cost,V.fermat=old,flt
    env,pair,free,scans,cuts=C.project(w)
    z=dict(scope=[12,16,P,6],interior=len(w['interior']),named=len(w['named_open']),free=len(free),env=list(map(len,env)),indices=[i for _,i,_ in w['blocks']],carriers=[])
    for j,f in enumerate(env):
        if f:
            r=C.carrier(w,j,f,budget=350000,early=False);r['remaining']=len(r['remaining']);z['carriers'].append(r)
    z['closed']=not any((z['interior'],z['named'],z['free'])) and all(a['complete'] and not a['open'] for a in z['carriers'])
    return (w,env,free,z) if return_data else z

if __name__=='__main__':print(json.dumps(run()),flush=True)
