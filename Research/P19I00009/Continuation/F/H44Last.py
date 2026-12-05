"""Final h44 L2/J2: exact named price plus conservative anonymous census."""
import argparse,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H44 import E,HINTS,J,L,R,V,setup
import Carrier as C
from Roles import T,S,known
from TightBank import cost
from PrimeFilter import accepts


def run(target, *, carrier_indices=(), check=False, projection=False):
    parent,sp=setup();assert 2 in sp['spectrum']
    rows={**parent,L:2};assert 2 in E.split(rows,J)
    rows[J]=2;X,out,D=E.state(rows)
    hints=known(rows,D,HINTS);assert 31 in hints
    ts={'both':(T,S,L,J),'L':(T,S,L),'J':(T,S,J)}[target]
    mod=C.V; function,flt=mod.cost,mod.fermat
    mod.fermat=accepts
    try:exact=cost(rows,ts,hints,details=True)
    finally:mod.fermat=flt
    if exact is None:return dict(targets=ts,unknown='bank')
    raw,worst,_,_,g=exact
    print(json.dumps(dict(stage='bank',targets=ts,gaps=g,raw_floor=len(str(int(raw)))-1,
                         worst_floor=len(str(int(raw/worst)))-1,strict=raw>R.B*worst)),flush=True)
    if raw<=R.B*worst:return dict(targets=ts,unknown='price')
    # Retain each guarded interior box independently. Avoid searching named
    # top-up options at each interval: generate exact affordable options once.
    from itertools import product
    from math import gcd,prod
    from Roles import peeled,mass
    from Emitter78 import parity_floor
    bs=peeled(rows,D,hints);assert bs is not None and all(gcd(z,d)==1 for _,d,z in bs)
    fo=mass(rows,D,bs,hints,X,out);assert fo
    old=tuple(parity_floor(z) for _,_,z in bs)
    odds=tuple(max(f,C.parity(z,2*d,cut=1000001)) for f,(_,d,z) in zip(old,bs))
    fo=fo//prod(old)*prod(odds);qcap=R.B//fo
    caps=tuple(R.B//(fo//(Z*f)) for (_,_,Z),f in zip(bs,odds))
    pw=tuple(tuple(p**i for i in range(a+1)) for p,a in zip(ts,g))
    coords=[];ext=[]
    for ids in product(*(range(a+1) for a in g)):
        m=prod(a[j] for a,j in zip(pw,ids));lo=max(5,2*m-1);hi=int(R.B*m*m/raw)
        if lo>hi:continue
        coords.append((ids,m,lo,hi))
        if lo<=qcap:ext.append((ids,m,lo,min(qcap,hi)))
    print(json.dumps(dict(stage='coordinates_built',interior_candidates=len(coords),exterior_candidates=len(ext))),flush=True)
    ct,inside=C.interior(D,bs,coords)
    print(json.dumps(dict(stage='interior_done',interior=len(inside),stats=ct)),flush=True)
    named=[];sorted_ext=sorted(ext,key=lambda x:x[2]);lower=[v[2] for v in sorted_ext]
    for p in hints:
        c=V(D,p);mu=None
        for e in range(c+c%2,(R.B//X).bit_length()+1,2):
            up=p**(e-c)
            if up>R.B//(X*D):break
            sig=R.C.sigma(p,e)
            if any(V(sig,t)+V(out,t)>a for t,a in rows.items()):continue
            if mu is None:mu=up
            ret=tuple(V(sig,t) for t in ts);H2=prod(a[j] for a,j in zip(pw,ret))**2
            limit=min(R.B//(fo//mu*up),sig)
            # Hoist exact rational arithmetic out of all coordinate loops.
            from bisect import bisect_right
            wd=p**e; y=(R.B*exact[2][p]*H2)/(raw*wd)
            yn,yd=y.numerator,y.denominator
            es = sorted_ext[:bisect_right(lower,limit)]
            for ids,m,lo,hi in es:
                if lo*yd>m*m*yn or any(i+j>a for i,j,a in zip(ids,ret,g)):continue
                named.append((p,ids));break
    data=dict(X=X,out=out,D=D,raw=raw,gaps=g,r=rows,ts=ts,names=hints,blocks=bs,pw=pw,
              coords=ext,interior=inside,named_open=named,odds=odds,caps=caps,F0=fo,qcap=qcap)
    print(json.dumps(dict(stage='coordinates',coords=len(data['coords']),interior=len(data['interior']),named=len(data['named_open']))),flush=True)
    env,pairs,free,scans,cuts=C.project(data)
    indices=[d for _,d,_ in data['blocks']]
    report=dict(scope=[12,44,L,2,J,2],targets=ts,named_nonlinear_excluded=True,
                named_nonlinear_floor=len(str(int(raw/worst)))-1,interior=len(data['interior']),
                named=len(data['named_open']),free=len(free),pairs=pairs,env=list(map(len,env)),indices=indices)
    if check:
        assert target=='both' and report['named_nonlinear_floor']==2528
        assert ct==[{'reciprocal_windows':217,'squared_cuts':217},{},{}] and not inside and not named
        assert len(free)==3526 and indices==[13,45,3] and list(map(len,env))==[1782,1290,1234]
    if projection:
        assert not carrier_indices
        return data,env,free,report
    report['carrier']={}
    todo=set(carrier_indices);assert todo<=set(indices)
    for i,d in enumerate(indices):
        if d not in todo:continue
        cert=C.carrier(data,i,env[i],budget=350000,early=False)
        remain=cert.pop('remaining')
        cert['sampled_windows']=len(remain)
        cert['integer_divisor_samples']=sum(l==u and c==v for _,_,l,u,c,v,_ in remain)
        report['carrier'][d]=cert
    report['open_roles']=(['interior'] if inside else [])+(['named_exterior'] if named else [])+(['free_exterior'] if free else [])
    report['open_roles'] += [f'carrier_{d}' for d,part in zip(indices,env) if part and (
        d not in report['carrier'] or report['carrier'][d]['open'] or not report['carrier'][d]['complete'])]
    report['closed']=not report['open_roles']
    return report


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--target',choices=('both','L','J'),default='both');ap.add_argument('--check',action='store_true');ap.add_argument('--carrier',type=int,nargs='*',default=());a=ap.parse_args()
    z=run(a.target,carrier_indices=a.carrier,check=a.check)
    if a.check:assert 'open_roles' in z and not z['interior'] and not z['named']
    print(json.dumps(z),flush=True)
