"""Bounded scoped f12/h48 scout using authenticated cyclotomic output factors."""
from argparse import ArgumentParser
from pathlib import Path
import json
import subprocess
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Mid import P,prep70,F,K,P6,P8,reserve
from Scope import E,O,R,seed
from Roles import T,S,part,known,screen

FACTORS=(29,)

def check(a,mode='first',target='primary'):
    assert __debug__ and mode=='first'
    prep70(2); root=seed(48)
    assert R.C.sigma(S,48)==part(S,7)*part(S,49)
    assert all(O.owner_registry()(p) and R.C.sigma(S,48)%p==0 for p in FACTORS)
    assert a in E.split(root,P)
    rows={**root,P:a}; _,out,D=E.state(rows)
    hints=tuple(set(FACTORS)|set(F.get(a,()))|set({6:P6,8:P8}.get(a,())))
    info=dict(scope=[12,48,P,a]); ts=(T,S,P) if target=='primary' and a>R.C.valuation(out,P) else (T,S)
    if not a%2:
        z=reserve(rows,known(rows,D,hints))
        if z['closed']:return dict(info,**z)
    return dict(info,**screen(rows,ts,hints,layer='first'))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('heights',type=int,nargs='*');p.add_argument('--seconds',type=int,default=30)
    p.add_argument('--mode',choices=('first',),default='first');p.add_argument('--target',choices=('pair','primary'),default='primary')
    p.add_argument('--worker',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.worker:
        h,=a.heights;o=check(h,a.mode,a.target)
        if a.check:assert o['closed']
        print(json.dumps(o),flush=True)
    else:
        prep70(2)
        for h in a.heights or E.split(seed(48),P):
            flag=['--check'] if a.check else []
            cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(h),'--mode',a.mode,'--target',a.target,'--worker',*flag]
            try:subprocess.run(cmd,check=True,timeout=a.seconds)
            except subprocess.TimeoutExpired:
                if a.check:raise
                print(json.dumps(dict(scope=[12,48,P,h],status='TIMEOUT')),flush=True)
