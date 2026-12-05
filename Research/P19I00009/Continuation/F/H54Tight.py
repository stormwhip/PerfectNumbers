"""Scoped h54 lower and middle first-owner prices with exact prepaid census."""
import argparse,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H54 import E,HERE,HINTS,L,O,R,Roles,T,S,V,exact_split,registry,root
from Carrier import output,project,carrier
from TightBank import cost
from PrimeFilter import accepts


M=829663883279532668722402777
FL2=(3,19,397,188707,126436024459,5250336082939,M)

def nested(parent):
    from math import prod
    reg=registry((HERE/'H54Primes.json',HERE/'H54NestedPrimes.json'))
    O.owner_registry=lambda:reg
    assert all(reg(p) for p in FL2) and prod(FL2)==R.C.sigma(L,2)
    assert 2 in E.split(parent,L)
    rows={**parent,L:2}
    sp=exact_split(rows,M,[1,2,4,5,6,8,9,10,12,13,14]);assert sp['first_unaffordable']==31
    return rows,sp


def evaluate(parent,e,owner=L,hints=(),additional=()):
    rows={**parent,owner:e};_,out,D=E.state(rows)
    names=Roles.known(rows,D,(*HINTS,*hints))
    ts=tuple(p for p in (T,S,owner,*additional) if V(out,p)<rows[p]);assert len(ts)>=2
    mod=Roles.V
    old,old_f=mod.cost,mod.fermat
    mod.cost,mod.fermat=cost,accepts
    try:
        if e%2:return Roles.screen(rows,ts,names,layer='first')
        w=output(rows,ts,names)
    finally:mod.cost,mod.fermat=old,old_f
    env,pairs,free,trials,cuts=project(w)
    result=dict(interior=len(w['interior']),named=len(w['named_open']),free=len(free),env=list(map(len,env)),pairs=pairs,
                indices=[d for _,d,_ in w['blocks']],floor=len(str(int(w['raw'])))-1)
    if not any((w['interior'],w['named_open'],free)):
        details=[carrier(w,i,v,budget=350000,early=True) for i,v in enumerate(env) if v]
        result.update(carriers=details,closed=all(d['complete'] and not d['open'] for d in details))
    else:result['closed']=False
    return result


def check():
    parent=root()
    primary=exact_split(parent,L,[1,2,4,5,6,8,9,10,12,13,14]);assert primary['first_unaffordable']==31
    from H54 import check_low
    z=check_low(parent,L,1);assert z['closed'] and z['floor']==2402
    print(json.dumps(z),flush=True)
    done={1}
    for e in (4,5,6,8,9,10,12):
        z=evaluate(parent,e);assert z['closed']
        done.add(e);print(json.dumps(dict(scope=[12,54,L,e],**z)),flush=True)
    for e in (13,14):
        z=check_low(parent,L,e);assert z['closed']
        if e==14:assert z['price_coordinates']==z['interior']==z['exterior']==0 and z['nonlin_floor']==3483
        else:assert z['why']=='fixed_euler' and z['floor']==3470
        done.add(e);print(json.dumps(z),flush=True)
    assert set(primary['spectrum'])-done=={2}
    rows,secondary=nested(parent);secondary_done=[]
    for e in secondary['spectrum']:
        if e==2:continue
        z=evaluate(rows,e,M,(*FL2,73,17791,541,207521));assert z['closed']
        secondary_done.append(e);print(json.dumps(dict(scope=[12,54,L,2,M,e],**z)),flush=True)
    assert set(secondary['spectrum'])-set(secondary_done)=={2}
    return dict(f=12,h=54,primary=primary,secondary=secondary,primary_closed=sorted(done),secondary_closed=secondary_done,
                remaining=[[2,2]],whole_cell=False)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('heights',type=int,nargs='*');ap.add_argument('--nested',action='store_true');ap.add_argument('--four',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();assert not a.four or a.nested
    if a.check:
        assert not a.heights and not a.nested
        print(json.dumps(check()),flush=True)
        raise SystemExit
    rows=root();owner=L;prefix=[];hints=();sp=E.split(rows,L)
    if a.nested:
        rows,z=nested(rows);print(json.dumps(z),flush=True)
        owner=M;prefix=[L,2];hints=(*FL2,73,17791,541,207521);sp=z['spectrum']
    for e in a.heights:
        assert e in sp and (a.nested or e not in (1,13,14))
        print(json.dumps(dict(scope=[12,54,*prefix,owner,e],**evaluate(rows,e,owner,hints,(L,) if a.four else ()))),flush=True)
