"""Bounded tight-budget role benchmark for h60's final P2 children."""
import argparse,json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import P,Q,build
from Part60V2 import REMAIN
from Scope import E
from Roles import T,S,known
import Carrier
import TightBank
from PrimeFilter import accepts


def check(b,which,project_only=False):
    assert __debug__ and b in REMAIN
    r,hints,_=build(60,2,b); names=known(r,E.state(r)[2],hints)
    ts=(T,S,P,Q[2]) if which=='both' else (T,S,P)
    old,old_f=Carrier.V.cost,Carrier.V.fermat
    Carrier.V.cost,Carrier.V.fermat=TightBank.cost,accepts
    try:z=Carrier.output(r,ts,names)
    finally:Carrier.V.cost,Carrier.V.fermat=old,old_f
    env,pairs,free,trials,cuts=Carrier.project(z)
    print(json.dumps(dict(stage='project',scope=[12,60,P,2,Q[2],b],which=which,free=len(free),free_coords=len({col[0] for col in free}),
                          pairs=pairs,interior=len(z['interior']),named=len(z['named_open']),floor=len(str(int(z['raw'])))-1)),flush=True)
    res=[]
    if not project_only:
        for j,one in enumerate(env):res.append(Carrier.carrier(z,j,one,budget=350000))
    return dict(scope=[12,60,P,2,Q[2],b],which=which,free=len(free),free_trials=trials,coord_cuts=cuts,
                incomplete=project_only,interior=len(z['interior']),named=len(z['named_open']),
                carriers=[{k:v for k,v in g.items() if k!='remaining'} for g in res],
                closed=not(project_only or free or z['interior'] or z['named_open'] or any(g['open'] or not g['complete'] for g in res)))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int,nargs='+',choices=REMAIN)
    p.add_argument('--target',choices=('first','both'),default='both');p.add_argument('--seconds',type=int,default=45)
    p.add_argument('--worker',action='store_true');p.add_argument('--project',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.worker:
        b,=a.height; z=check(b,a.target,a.project);print(json.dumps(z),flush=True)
        if a.check:assert z['closed']
        return
    for b in a.height:
        p=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(b),'--worker','--target',a.target]
        if a.project:p.append('--project')
        if a.check:p.append('--check')
        try:subprocess.run(p,check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:
            if a.check:raise
            print(json.dumps(dict(scope=[12,60,P,2,Q[2],b],status='TIMEOUT')),flush=True)


if __name__=='__main__':main()
