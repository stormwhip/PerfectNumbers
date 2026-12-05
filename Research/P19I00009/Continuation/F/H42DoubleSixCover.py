"""Rebuild the secondary-sixth output under the h42 double square."""
import sys,json
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42DoubleTails as D
K=D.K
FS=(25033195069,173871231794009,851208737933,203513677996903,3091559354770017136950015793)
LOW={1:(2,149,10374360250906097775000053),2:(3,3185913081355334893849722368294004725277934946633144881)}

def setup():
    r,s,h,p=D.setup();assert 6 in K.H.F.E.split(r,p);r[p]=6;s += [p,6];old=K.H.O.owner_registry();ec=K.H.registry(tuple(HERE/n for n in ('H42DoubleSixPrimes.json','H42DoubleSixLowPrimes.json')));K.H.O.owner_registry=lambda:lambda t:old(t) or ec(t)
    assert prod(FS)==K.H.F.R.C.sigma(p,6);t=FS[-1];h=(*h,*FS,*(v for fs in LOW.values() for v in fs));assert all(K.H.O.owner_registry()(v) for v in h)
    for e,fs in LOW.items():assert prod(fs)==K.H.F.R.C.sigma(t,e)
    return r,s,h,t

def check():
    r,s,h,t=setup();ax=K.Z.exact_split(r,t,[1,2,4,5,6,8,9,10,12,13,14]);kids=[]
    for e in ax['spectrum']:
        w={**r,t:e};ss=s+[t,e]
        if e in LOW:
            q=LOW[e][-1];sub=K.Z.exact_split(w,q,K.H.F.E.split(w,q));low=[K.Z.close_leaf({**w,q:j},ss+[q,j],h) for j in sub['spectrum']];assert all(v['closed'] for v in low);kids.append(dict(scope=ss,split=sub,leaves=low,closed=True))
        else:kids.append(K.Z.close_leaf(w,ss,h))
    assert all(v['closed'] for v in kids);return dict(scope=s,split=ax,leaves=kids,closed=True)

if __name__=='__main__':print(json.dumps(check()))
