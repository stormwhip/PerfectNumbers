"""Forced axes on the three residual paths in the f12/h18 cell."""
from math import prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H18 as H
from Close22 import close_leaf,exact_split

FA={2:(3,7,2989447,2313944466986071,198985437910144869186828920307654094304700613234605783654509098740658429),
    4:(11,421,53790241726458185360664221,83639576593763898000866201308374471131667821257977428049322808444209751575049240258227707646494329647568643372082810905999582847680981775974951843068261860000818205996931),
    6:(7,71,1471,591864079014146745371503)}


LOW={2:(3,12157,255790897,803299069,10053572167,234724815477957037,2238995209293210083555824180695091977491818102792453863818453528929496566659033880052768347183),
     6:(3,13,19,61,7749896861292098445620782596627489562182913)}


def setup(e):
    base,ax,sq,bx=H.setup();assert e in ax['spectrum']
    p=H.P if e!=2 else H.Q;r={**(base if e!=2 else sq),p:e}
    path=[12,18,H.P,e] if e!=2 else [12,18,H.P,2,H.Q,2]
    assert e!=2 or 2 in bx['spectrum']
    fs=FA[e];reg=H.registry((HERE/'H18Primes.json',HERE/'H14H18DescPrimes.json',HERE/'H18LowSquarePrimes.json'));H.O.owner_registry=lambda:reg
    assert all(reg(q) for q in fs) and H.R.C.sigma(p,e)%prod(fs)==0
    extra=LOW.get(e,())
    assert not extra or (prod(extra)==H.R.C.sigma(fs[-1],2) and all(reg(q) for q in extra))
    return r,path,(*H.F,*H.G,*fs,*extra),fs[-1]


def check(a):
    r,s,h,p=setup(a);domain={4:[2],2:[1,2,4,5,6],6:list(range(2,15,2))}[a]
    sp=exact_split(r,p,domain);leaves=[]
    for e in domain:
        w={**r,p:e};path=s+[p,e]
        if a==e==2:
            q=LOW[2][-1];ax=exact_split(w,q,[2,4]);kids=[close_leaf({**w,q:j},path+[q,j],h) for j in ax['spectrum']]
            assert all(x['closed'] for x in kids)
            leaves.append(dict(scope=path,split=ax,children=kids,closed=True))
        else:leaves.append(close_leaf(w,path,h))
    assert all(x['closed'] for x in leaves)
    return dict(scope=s,split=sp,leaves=leaves,closed=True)


if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
