"""Scoped h66 high mandatory-owner covers; no whole-cell claim."""
import json
from math import prod
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'B')]
from Probe import E,O,R,P,Q,H,Roles,registry,seed
from Close64 import exact_split
from Linear import part

V=R.C.valuation
B=R.B
SPEC=(1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32)
HINTS=(Q,405041871821,H,4872809107,5171,3061,3691,367831)


def named_reserve(rows,names):
    X,out,D=E.state(rows);base=X*D
    fixed=any(e%2 for e in rows.values());options={}
    for q in names:
        assert O.owner_registry()(q)
        c=V(D,q);best=[None,None];e=c
        while base*q**(e-c)<=B:
            if not e%2 or (not fixed and q%4==e%4==1):
                sig=R.C.sigma(q,e)
                if all(V(out,t)+V(sig,t)<=a for t,a in rows.items()) and best[e%2] is None:
                    best[e%2]=q**(e-c)
            e+=1
        options[q]=best
    feasible=[]
    for euler in ((None,) if fixed else (None,*names)):
        factors=tuple(v[q==euler] for q,v in options.items())
        if all(f is not None for f in factors):feasible.append(prod(factors)*base)
    return dict(method='reserve',owners=len(names),closed=not feasible or min(feasible)>B,
                floor=len(str(min(feasible)))-1 if feasible else None)


def run():
    assert __debug__
    hist=HERE.parents[1]/'B'
    reg=registry((hist.parent/'F/H78V4Registry.json',))
    O.owner_registry=lambda:reg
    root=seed(66)
    assert reg(Q) and V(part(R.SECOND[12],67),Q)==V(E.state(root)[2],Q)==1
    sp=exact_split(root,P,list(SPEC));print(json.dumps(sp),flush=True)
    todo=[];closed=set()
    for e in reversed(SPEC):
        if e<13:break
        rows={**root,P:e}
        D=E.state(rows)[2];names=Roles.known(rows,D,HINTS)
        z=named_reserve(rows,names)
        print(json.dumps(dict(scope=[12,66,P,e],**z)),flush=True)
        if z['closed']:closed.add(e)
        else:todo.append((e,rows,names))
    for e,rows,names in todo[:4]:
        out=E.state(rows)[1]
        ts=tuple(t for t in (Roles.T,Roles.S,P) if V(out,t)<rows[t]);assert len(ts)>=2
        z=Roles.screen(rows,ts,names,layer='first')
        if z['closed']:closed.add(e)
        print(json.dumps(dict(scope=[12,66,P,e],method='role_screen',**z)),flush=True)
    assert closed=={25,26,28,29,30,32}
    result=dict(f=12,h=66,owner=P,closed_heights=sorted(closed),whole_cell=False)
    print(json.dumps(result),flush=True)
    return result


if __name__=='__main__':run()
