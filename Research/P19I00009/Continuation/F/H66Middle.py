"""Exact h66 middle-primary branches with independent sigma authentication."""
import argparse,json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66High import E,HERE,HINTS,O,P,Q,R,Roles,SPEC,exact_split,named_reserve,part,registry,seed
from H72V10 import FACT as F10
from H72V12 import FACT as F12
V=R.C.valuation


def setup():
    assert __debug__
    hist=HERE.parents[1]/'B';pack=hist/'Packets'
    reg=registry((hist.parent/'F/H78V4Registry.json',pack/'H72V10Primes.json',pack/'H72V12Primes.json'))
    O.owner_registry=lambda:reg
    root=seed(66);sp=exact_split(root,P,list(SPEC));assert sp['first_unaffordable']==66
    assert reg(Q) and V(part(R.SECOND[12],67),Q)==V(E.state(root)[2],Q)==1
    for e,fs in ((10,F10),(12,F12)):
        assert all(reg(p) for p in fs) and prod(fs)==R.C.sigma(P,e)
    return root,sp


def run(root,e):
    rows={**root,P:e};_,out,D=E.state(rows)
    names=Roles.known(rows,D,(*HINTS,*F10,*F12))
    ts=tuple(t for t in (Roles.T,Roles.S,P) if V(out,t)<rows[t]);assert len(ts)>=2
    z=named_reserve(rows,names)
    if z['closed']:return z
    if e%2:return Roles.screen(rows,ts,names,layer='first')
    from Carrier import output,project,carrier
    data=output(rows,ts,names);env,pairs,free,scans,cuts=project(data)
    result=dict(interior=len(data['interior']),named=len(data['named_open']),free=len(free),pairs=pairs,
                env=list(map(len,env)),indices=[d for _,d,_ in data['blocks']])
    if not any((data['interior'],data['named_open'],free)):
        vals=[carrier(data,j,one,budget=350000,early=True) for j,one in enumerate(env) if one]
        result.update(carriers=vals,closed=all(x['complete'] and not x['open'] for x in vals))
    else:result['closed']=False
    return result


def check(heights=(9,13,10,12,14,16)):
    root,sp=setup();print(json.dumps(sp),flush=True)
    allowed={9:2812,13:2869,10:None,12:None,14:None,16:None}
    assert heights and len(set(heights))==len(heights)
    for e in heights:
        assert e in allowed and e in sp['spectrum']
        z=run(root,e);assert z['closed']
        if e%2:assert z['why']=='fixed_euler' and z['floor']==allowed[e]
        else:assert z['interior']==z['named']==z['free']==0 and not any(z['pairs']+z['env']) and not z['carriers']
        print(json.dumps(dict(scope=[12,66,P,e],**z)),flush=True)
    return dict(f=12,h=66,owner=P,closed_heights=sorted(heights),whole_cell=False)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('heights',type=int,nargs='*');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    if a.check:print(json.dumps(check(tuple(a.heights)) if a.heights else check()),flush=True)
    else:
        root,sp=setup();print(json.dumps(sp),flush=True)
        for e in a.heights:
            assert e in (9,10,12,13,14,16) and e in sp['spectrum']
            print(json.dumps(dict(scope=[12,66,P,e],**run(root,e)),default=str),flush=True)
