"""Second bounded h66 high-middle projection; no whole-cell claim."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66High import E,HERE,HINTS,O,P,Q,R,Roles,SPEC,exact_split,named_reserve,part,registry,seed


def run():
    assert __debug__
    hist=HERE.parents[1]/'B'
    reg=registry((hist.parent/'F/H78V4Registry.json',))
    O.owner_registry=lambda:reg
    root=seed(66);v=R.C.valuation
    assert reg(Q) and v(part(R.SECOND[12],67),Q)==v(E.state(root)[2],Q)==1
    sp=exact_split(root,P,list(SPEC));assert sp['first_unaffordable']==66
    floors={21:3173,17:3054,24:3289,22:3142,20:3137,18:2996}
    for e in floors:
        assert e in sp['spectrum']
        rows={**root,P:e};_,out,D=E.state(rows)
        names=Roles.known(rows,D,HINTS)
        z=named_reserve(rows,names);method='reserve'
        if not z['closed']:
            ts=tuple(t for t in (Roles.T,Roles.S,P) if v(out,t)<rows[t]);assert len(ts)>=2
            z=Roles.screen(rows,ts,names,layer='first');method='role_screen'
        assert z['closed'] and method=='role_screen' and z['nonlin_floor']==floors[e]
        if e%2:assert z['why']=='fixed_euler'
        else:assert z['interior']==z['exterior']==0
        print(json.dumps(dict(scope=[12,66,P,e],method=method,**z)),flush=True)
    print(json.dumps(dict(f=12,h=66,owner=P,closed_heights=sorted(floors),whole_cell=False)),flush=True)


if __name__=='__main__':run()
