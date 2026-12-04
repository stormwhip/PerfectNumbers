"""h18 lower exact scout with bounded independent reduced receiver sets."""
import json,sys
from pathlib import Path
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H18 import setup,P,Q,F,G,E,R,O
from H22 import abundant,I
from Roles import known,T,S,screen,V
from H54Tight import cost,accepts
from PrimeFilter import primes
import Carrier as C


def run(k,mode='screen'):
    p,sp,r,s=setup()
    if k in (2,4):r[Q]=k;assert k in s['spectrum'];scope=[12,18,P,2,Q,k];last=Q
    else:
        assert k in (6,8);h=6 if k==6 else 4;r={**p,P:h};scope=[12,18,P,h];last=P
    h=(*F,*G,2989447);assert O.owner_registry()(2989447) and R.C.sigma(Q,2)%2989447==0
    X,o,D=E.state(r);a,ns=abundant(r,h)
    if a>2:return dict(scope=scope,why='abundance',closed=True)
    ban=tuple(q for q in primes(500) if q>2 and q not in ns and q not in r and a*I(q,1 if not any(i%2 for i in r.values()) and q%4==1 else 2)>2)
    t=tuple(q for q in (T,S,last) if R.C.valuation(o,q)<r[q]);print(json.dumps(dict(stage='state',scope=scope,bans=ban,targets=t)),flush=True)
    old,flt,rat=V.cost,V.fermat,V.ratio
    def ratio(p,k,tt,gg,rr,out):
        if p in ban or any(R.C.sigma(p,k)%q==0 for q in ban):return None
        return rat(p,k,tt,gg,rr,out)
    V.cost,V.fermat,V.ratio=cost,lambda p:p not in ban and accepts(p),ratio
    try:
        if mode=='screen':z=screen(r,t,ns,layer='first')
        else:
            d=C.output(r,t,ns);env,pair,free,scans,cuts=C.project(d)
            z=dict(interior=len(d['interior']),named=len(d['named_open']),free=len(free),env=list(map(len,env)),indices=[i for _,i,_ in d['blocks']],closed=False)
            if mode=='data':return d,env,free,ban,z
            print(json.dumps(dict(scope=scope,**z)),flush=True)
            z['carriers']=[]
            for j,g in enumerate(env):
                if g:
                    c=C.carrier(d,j,g,budget=350000,early=False);c['remaining']=len(c['remaining']);print(json.dumps(c),flush=True);z['carriers'].append(c)
            z['closed']=not any((z['interior'],z['named'],z['free'])) and all(c['complete'] and not c['open'] for c in z['carriers'])
    finally:V.cost,V.fermat,V.ratio=old,flt,rat
    return dict(scope=scope,**z)

if __name__=='__main__':
    mode='all' if '--all' in sys.argv else 'screen'
    for k in map(int,(x for x in sys.argv[1:] if x!='--all')):print(json.dumps(run(k,mode)),flush=True)
