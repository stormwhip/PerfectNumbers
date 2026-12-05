"""Exact h66 primary-two secondary owner, scoped finite screens."""
import argparse,json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66High import E,HERE,HINTS,O,P,Q,R,Roles,SPEC,exact_split,named_reserve,part,registry,seed
from Low70 import F,K,LARGE,WITNESSES
A=40043070799
V=R.C.valuation


def setup():
    assert __debug__
    hist=HERE.parents[1]/'B';pack=hist/'Packets'
    reg=registry((*sorted(pack.glob('*Primes.json')),hist.parent/'F/H78V4Registry.json'))
    m=prod(p**e for p,e,_ in WITNESSES)
    assert (LARGE-1)%m==0 and m*m>LARGE and all(reg(p) and pow(a,LARGE-1,LARGE)==1 and gcd(pow(a,(LARGE-1)//p,LARGE)-1,LARGE)==1 for p,_,a in WITNESSES)
    O.owner_registry=lambda:lambda p:p==LARGE or reg(p)
    root=seed(66);sp=exact_split(root,P,list(SPEC));assert sp['first_unaffordable']==66
    assert reg(Q) and V(part(R.SECOND[12],67),Q)==V(E.state(root)[2],Q)==1
    assert all(reg(p) for p in F[2]) and prod(F[2])==R.C.sigma(P,2)
    rows={**root,P:2};sp=exact_split(rows,A,list(range(2,35,2)));assert sp['first_unaffordable']==71
    return rows,sp


def state(parent,e,targets):
    rows={**parent,A:e};_,out,D=E.state(rows)
    names=Roles.known(rows,D,(*HINTS,*F[2],*K.get((2,e),())))
    add={'P':(P,),'A':(A,),'PA':(P,A)}[targets]
    ts=tuple(t for t in (Roles.T,Roles.S,*add) if V(out,t)<rows[t]);assert len(ts)>=2
    return rows,names,ts


def run(parent,e,targets,layer):
    rows,names,ts=state(parent,e,targets)
    z=named_reserve(rows,names)
    if z['closed'] or layer=='reserve':return z
    if layer=='price':return Roles.screen(rows,ts,names,layer='first')
    from Carrier import output,project,carrier
    data=output(rows,ts,names);env,pairs,free,scans,cuts=project(data)
    result=dict(gaps=data['gaps'],targets=ts,interior=len(data['interior']),named=len(data['named_open']),free=len(free),pairs=pairs,
                env=list(map(len,env)),indices=[d for _,d,_ in data['blocks']])
    if layer=='deep' and not any((data['interior'],data['named_open'],free)):
        vals=[carrier(data,j,one,budget=350000,early=True) for j,one in enumerate(env) if one]
        result.update(carriers=vals,closed=all(x['complete'] and not x['open'] for x in vals))
    else:result['closed']=not any((data['interior'],data['named_open'],free,*env))
    return result


def check(heights=tuple(range(4,35,2))):
    rows,sp=setup();print(json.dumps(sp),flush=True)
    assert len(heights)==len(set(heights)) and heights
    deep={4,6,8,10,14,16,18}
    for e in heights:
        assert e in sp['spectrum'] and e!=2
        z=run(rows,e,'P','deep' if e in deep else 'price');assert z['closed']
        if e in deep:
            assert z['interior']==z['named']==z['free']==0
            assert all(v['complete'] and not (v['open'] or v['remaining']) for v in z['carriers'])
        print(json.dumps(dict(scope=[12,66,P,2,A,e],**z)),flush=True)
    return dict(f=12,h=66,owner=P,primary_height=2,secondary_owner=A,
                secondary_closed=sorted(heights),remaining=sorted(set(sp['spectrum'])-set(heights)),whole_primary=False)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('heights',type=int,nargs='*');ap.add_argument('--targets',choices=('P','A','PA'),default='P');ap.add_argument('--layer',choices=('price','project','deep','reserve'),default='price');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    if a.check:print(json.dumps(check(tuple(a.heights)) if a.heights else check()),flush=True)
    else:
        rows,sp=setup();print(json.dumps(sp),flush=True)
        for e in a.heights:
            assert e in sp['spectrum']
            print(json.dumps(dict(scope=[12,66,P,2,A,e],**run(rows,e,a.targets,a.layer))),flush=True)
