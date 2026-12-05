"""Check the upper half of the obligatory square-output axis at h42/P2."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42OrdinaryResidual as K


def check():
    K.H.setup();r=K.seed(42);p=K.H.F.P;assert 2 in K.H.F.E.split(r,p);r[p]=2;s=[12,42,p,2]
    fs=(3,7,31,1747,124021,58777774029199);q=fs[-1];assert prod(fs)==K.H.F.R.C.sigma(p,2) and all(K.H.O.owner_registry()(t) for t in fs)
    ax=K.Z.exact_split(r,q,list(range(2,37,2)));cut=list(range(18,37,2));h=(*K.H.F.HINTS,*fs,11,2663)
    kids=[K.Z.close_leaf({**r,q:e},s+[q,e],h) for e in cut]
    ff=(11,101,60961811,6806041261,25893218900184011279458569825293521);t=ff[-1];old=K.H.O.owner_registry();ec=K.H.registry((HERE/'H42SquareQuarticPrime.json',));K.H.O.owner_registry=lambda:lambda v:old(v) or ec(v)
    assert prod(ff)==K.H.F.R.C.sigma(q,4) and all(K.H.O.owner_registry()(v) for v in ff);w={**r,q:4};ss=s+[q,4];sub=K.Z.exact_split(w,t,[1,2,4,5,6,8,9,10,12,13]);low=[K.Z.close_leaf({**w,t:e},ss+[t,e],(*h,*ff)) for e in sub['spectrum']];assert all(v['closed'] for v in low)
    cut.insert(0,4);kids.insert(0,dict(scope=ss,split=sub,leaves=low,closed=True));assert all(v['closed'] for v in kids)
    big,rem=divmod(K.H.F.R.C.sigma(q,16),239*3299);reg=K.H.O.owner_registry();cert=K.H.registry((HERE/'H42SquareSixteenPrime.json',));K.H.O.owner_registry=lambda:lambda v:reg(v) or cert(v)
    assert rem==0 and cert(big);w={**r,q:16};ss=s+[q,16];sub=K.Z.exact_split(w,big,[1]);leaf=K.Z.close_leaf({**w,big:1},ss+[big,1],(*h,239,3299,big));assert leaf['closed'];cut.insert(1,16);kids.insert(1,dict(scope=ss,split=sub,leaves=[leaf],closed=True))
    return dict(scope=s,split=ax,closed=cut,leaves=kids,remaining=sorted(set(ax['spectrum'])-set(cut)))


if __name__=='__main__':print(json.dumps(check()))
