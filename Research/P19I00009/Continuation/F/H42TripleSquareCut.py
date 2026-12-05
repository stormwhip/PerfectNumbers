"""Exact surviving heights under three square assignments in h42."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42DoubleTails as D
K=D.K

def check():
    r,s,h,p=D.setup();fs=(3,163,21757,12462616249229936551);q=fs[-1];assert 2 in K.H.F.E.split(r,p) and prod(fs)==K.H.F.R.C.sigma(p,2) and all(K.H.O.owner_registry()(z) for z in fs);r[p]=2;s += [p,2];h=(*h,*fs)
    ax=K.Z.exact_split(r,q,list(range(2,25,2)));cut=list(range(8,25,2));kids=[K.Z.close_leaf({**r,q:e},s+[q,e],h) for e in cut]
    ff=(5,11,182261,938080106044258241,4032759679389669341,636118729708866099405201609484951);t=ff[-1];old=K.H.O.owner_registry();ec=K.H.registry((HERE/'H42TriplePrimes.json',));K.H.O.owner_registry=lambda:lambda v:old(v) or ec(v)
    assert prod(ff)==K.H.F.R.C.sigma(q,4) and all(K.H.O.owner_registry()(v) for v in ff);w={**r,q:4};ss=s+[q,4];sub=K.Z.exact_split(w,t,list(range(2,13,2)));low=[K.Z.close_leaf({**w,t:e},ss+[t,e],(*h,*ff)) for e in sub['spectrum']];assert all(k['closed'] for k in low);cut.insert(0,4);kids.insert(0,dict(scope=ss,closed=True,split=sub,leaves=low));assert all(v['closed'] for v in kids)
    return dict(scope=s,split=ax,excluded=cut,leaves=kids,remaining=sorted(set(ax['spectrum'])-set(cut)))

if __name__=='__main__':print(json.dumps(check()))
