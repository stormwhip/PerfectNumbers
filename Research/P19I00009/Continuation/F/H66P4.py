"""Bounded h66/P4 forced secondary-owner refinement."""
import argparse,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66High import E,HERE,H,HINTS,O,P,Q,R,Roles,SPEC,exact_split,named_reserve,part,registry,seed
V=R.C.valuation


def setup():
    assert __debug__
    hist=HERE.parents[1]/'B'
    reg=registry((hist.parent/'F/H78V4Registry.json',))
    O.owner_registry=lambda:reg
    root=seed(66)
    assert reg(Q) and V(part(R.SECOND[12],67),Q)==V(E.state(root)[2],Q)==1
    assert 4 in exact_split(root,P,list(SPEC))['spectrum']
    parent={**root,P:4}; assert reg(H) and V(part(P,5),H)==V(E.state(parent)[2],H)==1
    spec=exact_split(parent,H,[1,2,4,5,6,8,9,10,12,13]);assert spec['first_unaffordable']==27
    return parent,spec


def state(parent,e):
    rows={**parent,H:e};_,out,D=E.state(rows)
    names=Roles.known(rows,D,(*HINTS,34499,1129,1597,63455983,1639195603,39565995230143,764129755702923013))
    ts=tuple(t for t in (Roles.T,Roles.S,H) if V(out,t)<rows[t]);assert len(ts)>=2
    return rows,names,ts


def screen(parent,e):
    rows,names,ts=state(parent,e)
    z=named_reserve(rows,names)
    if not z['closed']:
        z=Roles.screen(rows,ts,names,layer='first')
    return dict(scope=[12,66,P,4,H,e],**z)


def project_leaf(parent,e):
    from Carrier import output,project,carrier
    assert e in (2,4)
    rows,names,ts=state(parent,e);z=output(rows,ts,names)
    env,pairs,free,scans,cuts=project(z)
    assert not any((z['interior'],z['named_open'],free))
    stat=dict(e=e,interior=0,named=0,free=0,pairs=pairs,env=list(map(len,env)),indices=[d for _,d,_ in z['blocks']])
    if e==2:
        assert pairs==[2185,0] and stat['env']==[160,0] and stat['indices']==[13,67]
        val=carrier(z,0,env[0],budget=350000)
        assert val['complete'] and not val['open'] and not val['remaining'] and val['stats']['crt']==156
        stat['single_carrier']=val
    else:assert not any(env) and not any(pairs)
    return dict(scope=[12,66,P,4,H,e],closed=True,**stat)


def check():
    parent,sp=setup();print(json.dumps(sp),flush=True)
    covered=[]
    for e in sp['spectrum']:
        z=project_leaf(parent,e) if e in (2,4) else screen(parent,e)
        assert z['closed'] and e not in covered
        print(json.dumps(z),flush=True);covered.append(e)
    assert covered==sp['spectrum']
    return dict(f=12,h=66,owner=P,closed_height=4,secondary=sp,covered=covered,whole_cell=False)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('heights',type=int,nargs='*');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    if a.check:
        assert not a.heights
        print(json.dumps(check()),flush=True)
    else:
        parent,sp=setup();print(json.dumps(sp),flush=True)
        for e in a.heights:
            assert e in sp['spectrum']
            print(json.dumps(project_leaf(parent,e) if e in (2,4) else screen(parent,e)),flush=True)
