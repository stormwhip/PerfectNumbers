"""Exact prepaid h48 primary role projections (bounded discovery)."""
from argparse import ArgumentParser
from pathlib import Path
import json
import subprocess
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H48High import SHORT,E,O,R,S,P,seed,part,prep70
from H48Scout import F,P6,P8
from Roles import T,known,screen
from Carrier import output,project,carrier
from TightBank import cost
from PrimeFilter import accepts
import Roles


def evaluate(a,cap=350000,receiver=387764891790389,b=None):
    assert __debug__
    prep70(2); r=seed(48); assert all(O.owner_registry()(q) for q in SHORT)
    assert R.C.sigma(S,48)%(receiver or 1)==0 and a in E.split(r,P)
    r[P]=a
    if b is not None:
        assert b in E.split(r,receiver);r[receiver]=b
    _,y,D=E.state(r)
    ts=tuple(q for q in (T,S,P,receiver) if q in r and r[q]>R.C.valuation(y,q)); assert len(ts)>=2
    hints=tuple(set(SHORT)|set(F.get(a,()))|set({6:P6,8:P8}.get(a,())))
    n=known(r,D,hints); old,oldf=Roles.V.cost,Roles.V.fermat
    Roles.V.cost,Roles.V.fermat=cost,accepts
    key=[12,48,P,a]+([receiver,b] if b is not None else [])
    try:
        if any(e%2 for e in r.values()):return dict(scope=key,**screen(r,ts,hints,layer='first'))
        z=screen(r,ts,hints,layer='first')
        if z['closed']:return dict(scope=key,**z)
        v=cost(r,ts,n,details=True)
        if v is None or v[0]<=R.B*v[1]:
            return dict(scope=key,**z)
        data=output(r,ts,n)
    finally:Roles.V.cost,Roles.V.fermat=old,oldf
    env,pairs,free,_,_=project(data); stat=[]
    for j,c in enumerate(env):
        if c and not free and not data['named_open'] and not data['interior']:
            x=carrier(data,j,c,budget=cap); stat.append((x['complete'],x['open'],x['stats']))
    left=len(data['named_open'])+len(data['interior'])+len(free)
    return dict(scope=key,targets=list(ts),floor=len(str(int(data['raw'])))-1,named=len(data['named_open']),
                interior=len(data['interior']),free=len(free),pairs=pairs,carriers=stat,
                closed=not left and all(ok and not count for ok,count,_ in stat))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('a',type=int,nargs='+');p.add_argument('--worker',action='store_true')
    p.add_argument('--seconds',type=int,default=70);p.add_argument('--b',type=int);u=p.parse_args()
    if u.worker:
        a,=u.a;print(json.dumps(evaluate(a,b=u.b),sort_keys=True),flush=True)
    else:
        for a in u.a:
            argv=[] if u.b is None else ['--b',str(u.b)]
            cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a),'--worker',*argv]
            try:subprocess.run(cmd,check=True,timeout=u.seconds)
            except subprocess.TimeoutExpired:print(json.dumps(dict(scope=[12,48,P,a],b=u.b,status='TIMEOUT')),flush=True)
