"""Scoped h66 primary 5/6/8: bounded fixed-Euler and exterior projections."""
import argparse,json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66High import E,HERE,HINTS,O,P,Q,R,Roles,SPEC,exact_split,named_reserve,part,registry,seed
from H72V6 import FACT
V=R.C.valuation


def setup():
    assert __debug__
    hist=HERE.parents[1]/'B'
    reg=registry((hist.parent/'F/H78V4Registry.json',hist/'Packets/H72V6Primes.json'))
    O.owner_registry=lambda:reg
    root=seed(66);sp=exact_split(root,P,list(SPEC));assert sp['first_unaffordable']==66
    assert reg(Q) and V(part(R.SECOND[12],67),Q)==V(E.state(root)[2],Q)==1
    assert all(reg(p) for p in FACT) and prod(FACT)==R.C.sigma(P,6)
    return root,sp


def run(e,root,*,deep=False):
    rows={**root,P:e};_,out,D=E.state(rows)
    names=Roles.known(rows,D,(*HINTS,*FACT))
    ts=tuple(t for t in (Roles.T,Roles.S,P) if V(out,t)<rows[t]);assert len(ts)>=2
    z=named_reserve(rows,names)
    if z['closed']:return z
    if e==5 or not deep:return Roles.screen(rows,ts,names,layer='first')
    from Carrier import output,project,carrier
    data=output(rows,ts,names);env,pairs,free,scans,cuts=project(data)
    result=dict(interior=len(data['interior']),named=len(data['named_open']),free=len(free),pairs=pairs,
                env=list(map(len,env)),indices=[d for _,d,_ in data['blocks']])
    if not any((data['interior'],data['named_open'],free)):
        vals=[carrier(data,j,one,budget=350000,early=True) for j,one in enumerate(env) if one]
        result.update(carriers=vals,closed=all(x['complete'] and not x['open'] for x in vals))
    else:result['closed']=False
    return result


def check():
    root,sp=setup();print(json.dumps(sp),flush=True)
    expected={6:(608,98,39,36),8:(64552,1008,421,372)}
    for e in (5,6,8):
        assert e in sp['spectrum']
        z=run(e,root,deep=True);assert z['closed']
        if e==5:assert z['why']=='fixed_euler' and z['floor']==2620
        else:
            a,b,c,d=expected[e]
            assert z['interior']==z['named']==z['free']==0
            assert z['pairs'][0]==a and z['env'][0]==b and not any(z['pairs'][1:]+z['env'][1:])
            v,=z['carriers'];assert v['d']==13 and v['complete'] and not v['open'] and not v['remaining']
            assert v['stats']==dict(shape=c,crt=d)
        print(json.dumps(dict(scope=[12,66,P,e],**z)),flush=True)
    return dict(f=12,h=66,owner=P,closed_heights=[5,6,8],whole_cell=False)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('heights',type=int,nargs='*');ap.add_argument('--deep',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    if a.check:
        assert not a.heights and not a.deep
        print(json.dumps(check()),flush=True)
    else:
        root,sp=setup();print(json.dumps(sp),flush=True)
        for e in a.heights:
            assert e in (5,6,8) and e in sp['spectrum']
            print(json.dumps(dict(scope=[12,66,P,e],**run(e,root,deep=a.deep))),flush=True)
