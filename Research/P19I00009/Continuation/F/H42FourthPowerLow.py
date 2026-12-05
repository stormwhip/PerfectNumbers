"""Compulsory output axes after the h42 chain of four square assignments."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42DoubleTails as D
K=D.K
FS={2:(3,541,422512282687837,60116204267168124025675453),4:(31,281,1471,749941,150586077773140906534804181,1174373423043729757135741572500214024187319735261),6:(597409,117267176588809486824782603580795142918821591281536748293671455323466174885708415063181303148422854137430613656662749956784027)}

def setup():
    r,s,h,p=D.setup();old=K.H.O.owner_registry();ec=K.H.registry(tuple(HERE/n for n in ('H42DoubleSixPrimes.json','H42FourthPowerLowPrimes.json')));K.H.O.owner_registry=lambda:lambda v:old(v) or ec(v)
    for fs in [(3,163,21757,12462616249229936551),(3,73,6709,16464245491,6420586554530865014773)]:
        assert 2 in K.H.F.E.split(r,p) and prod(fs)==K.H.F.R.C.sigma(p,2) and all(K.H.O.owner_registry()(x) for x in fs);r[p]=2;s += [p,2];h=(*h,*fs);p=fs[-1]
    for e,fs in FS.items():assert prod(fs)==K.H.F.R.C.sigma(p,e) and all(K.H.O.owner_registry()(x) for x in fs)
    return r,s,(*h,*(v for fs in FS.values() for v in fs)),p

def check(e):
    r,s,h,p=setup();assert e in K.H.F.E.split(r,p);r[p]=e;s += [p,e];q=FS[e][-1];extra={}
    if e==2:
        old=K.H.O.owner_registry();ec=K.H.registry(tuple(HERE/n for n in ('H42FifthSquarePrime.json','H42SixthSquarePrime.json')));K.H.O.owner_registry=lambda:lambda v:old(v) or ec(v)
        ff=(3,31,433,523,3668295541,8293813997797,5640166956260416045537);gg=(3,31,2687029,1262478830947,100833423556683146777473);assert prod(ff)==K.H.F.R.C.sigma(q,2) and prod(gg)==K.H.F.R.C.sigma(ff[-1],2) and all(K.H.O.owner_registry()(v) for v in (*ff,*gg));extra={q:ff[-1],ff[-1]:gg[-1]};h=(*h,*ff,*gg)
    def go(w,path,t):
        ax=K.Z.exact_split(w,t,K.H.F.E.split(w,t));kids=[]
        for j in ax['spectrum']:
            ww={**w,t:j};ss=path+[t,j];kids.append(go(ww,ss,extra[t]) if j==2 and t in extra else K.Z.close_leaf(ww,ss,h))
        assert all(v['closed'] for v in kids);return dict(scope=path,split=ax,leaves=kids,closed=True)
    return go(r,s,q)

if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
