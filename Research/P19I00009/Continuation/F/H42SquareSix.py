"""Complete secondary sextic and fourteenth-power leaves of the h42 primary square."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42OrdinaryResidual as K


def check():
    K.H.setup();r=K.seed(42);p=K.H.F.P;q=58777774029199;s=[12,42,p,2];assert 2 in K.H.F.E.split(r,p);r[p]=2
    fs=(3,7,31,1747,124021,q);assert prod(fs)==K.H.F.R.C.sigma(p,2);ax=K.Z.exact_split(r,q,list(range(2,37,2)))
    old=K.H.O.owner_registry();ec=K.H.registry(tuple(HERE/n for n in ('H42SquareSixPrime.json','H42SquareSixDeepPrime.json')));K.H.O.owner_registry=lambda:lambda v:old(v) or ec(v)
    t=12984660216562960443335247056133747125834806971842810755458309742224589;v=133643391375432560248660214312148730791333455517837327426090320469842486616402094607576047155254113556601262065805738547358991
    h=(*K.H.F.HINTS,*fs,453680569987,t,2131,197337211297,v);assert all(K.H.O.owner_registry()(x) for x in (*fs,453680569987,t,2131,197337211297,v))
    assert K.H.F.R.C.sigma(q,6)==7*453680569987*t and K.H.F.R.C.sigma(t,2)==3*2131*197337211297*v
    w={**r,q:6};ss=s+[q,6];sub=K.Z.exact_split(w,t,[1,2,4,5,6]);kids=[]
    for e in sub['spectrum']:
        ww={**w,t:e};sc=ss+[t,e]
        if e==2:
            deep=K.Z.exact_split(ww,v,[2]);leaf=K.Z.close_leaf({**ww,v:2},sc+[v,2],h);assert leaf['closed'];kids.append(dict(scope=sc,closed=True,split=deep,leaves=[leaf]))
        else:kids.append(K.Z.close_leaf(ww,sc,h))
    assert all(k['closed'] for k in kids);out=[dict(scope=ss,closed=True,split=sub,leaves=kids),K.Z.close_leaf({**r,q:14},s+[q,14],h)];assert all(k['closed'] for k in out)
    return dict(scope=s,split=ax,excluded=[6,14],leaves=out)


if __name__=='__main__':print(json.dumps(check()))
