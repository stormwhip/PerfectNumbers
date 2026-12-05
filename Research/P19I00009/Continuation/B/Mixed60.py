"""h60 mixed compulsory owners: exact small splits and rational abundance."""
import argparse,json,sys,subprocess
from fractions import Fraction
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import P,build
from MidNext import AFTER
from Scope import E,O,R
from Roles import T,S,known,screen
from H72V2High import reserve
from Carrier import output,project,carrier
from H72V6 import FACT as F6
from H72V8 import FACT as F8

Q={1:28476955709,6:F6[-1],8:F8[-1]}
ACCEPTED={6:{4:('first',2754),6:('pair',2745)},8:{4:('first',2811),6:('pair',2751),8:('pair',2805)}}
NOTE={(1,2):(19,373,114425992166053993),(6,2):(3,), (6,4):(5,11,71,4392461),
      (6,6):(7,43,211,2549,1868777),(8,2):(3,49207,40479223),(8,6):(43,239,1093,2549,223273)}


def build_child(a,b):
    assert a in AFTER and a in Q
    rows,hints,_=build(60,a);q=Q[a]
    D=E.state(rows)[2];reg=O.owner_registry()
    assert reg(q) and R.C.valuation(D,q)==1
    spec=E.split(rows,q);assert b in spec
    if a in (6,8):assert prod(F6 if a==6 else F8)==R.C.sigma(P,a)
    additions=NOTE.get((a,b),())
    assert all(reg(p) and R.C.sigma(q,b)%p==0 for p in additions)
    rows[q]=b;_,out,D=E.state(rows)
    hints=tuple(set(hints)|set(additions)); return rows,out,D,hints,spec


def abund(rows,D,names):
    """Independent lower bound; compulsory exponents rounded for each Euler role."""
    old=prod(Fraction(R.C.sigma(p,e),p**e) for p,e in rows.items())
    fix=any(e%2 for e in rows.values());c={p:R.C.valuation(D,p) for p in names}
    best=[]
    for eu in (None,*(() if fix else (p for p in c if p%4==1))):
        ex={p:(v+(1-v)%4 if p==eu else v+v%2) for p,v in c.items()}
        best.append(old*prod(Fraction(R.C.sigma(p,e),p**e) for p,e in ex.items()))
    return min(best)


def compute(a,b,target='last', *, weak=False, first_only=False):
    rows,out,D,hints,spec=build_child(a,b); names=known(rows,D,hints)
    X=prod(p**e for p,e in rows.items());v=R.C.valuation
    z=abund(rows,D,names)
    scope=[12,60,P,a,Q[a],b]
    if z>2:return dict(scope=scope,why='abundancy',closed=True)
    if a%2==0:
        z=reserve(rows,names)
        if z['closed']:return dict(scope=scope,why='reserve',**z)
    if weak:return dict(scope=scope,raw_mass_floor=len(str(X*D))-1,closed=False)
    targets=(T,S,*( () if target=='pair' else (P,Q[a]) if target=='both' else (P,) if target=='first' else (Q[a],)))
    targets=tuple(p for p in targets if rows[p]>v(out,p))
    return dict(scope=scope,**screen(rows,targets,hints,layer='first' if first_only else 'all'))


def exterior(a,*,target='first',budget=350000):
    rows,out,D,hints,_=build_child(a,2)
    names=known(rows,D,hints)
    ts=(T,S,P,Q[a]) if target=='both' else (T,S,P)
    z=output(rows,ts,names)
    env,pairs,free,trials,cuts=project(z)
    results=[carrier(z,j,col,budget=budget) for j,col in enumerate(env)]
    stats=[{k:v for k,v in c.items() if k!='remaining'} for c in results]
    return dict(scope=[12,60,P,a,Q[a],2],targets=ts,free=len(free),free_div=trials,qcuts=cuts,
                named=len(z['named_open']),interior=len(z['interior']),carriers=stats,pairs=pairs,
                closed=not (free or z['named_open'] or z['interior'] or any(not c['complete'] or c['open'] for c in results)))


def accepted():
    plans={}
    for a,marks in ACCEPTED.items():
        _,_,_,_,es=build_child(a,2)
        assert es=={6:[2,4,6],8:[2,4,6,8]}[a]
        for b,(target,floor) in marks.items():
            z=compute(a,b,target,first_only=True)
            assert z['closed'] and z['scope']==[12,60,P,a,Q[a],b] and z['nonlin_floor']==floor
            assert z['interior']==z['exterior']==0
            print(json.dumps(z,sort_keys=True),flush=True)
        assert set(es)-set(marks)=={2}
        plans[a]=dict(owner=Q[a],closed_heights=sorted(marks),remaining=[2],spectrum=es)
    return dict(scope=[12,60],primary_owner=P,children=plans,whole_closed=False,status='OPEN')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('primary',type=int,nargs='?',choices=tuple(Q));p.add_argument('heights',type=int,nargs='*');p.add_argument('--weak',action='store_true')
    p.add_argument('--accepted',action='store_true');p.add_argument('--exterior',action='store_true')
    p.add_argument('--seconds',type=int,default=25);p.add_argument('--target',choices=('pair','first','last','both'),default='last')
    p.add_argument('--first-only',action='store_true')
    p.add_argument('--worker',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();assert __debug__
    if a.accepted:
        assert a.primary is None and not a.heights
        print(json.dumps(accepted(),sort_keys=True),flush=True);return
    if a.primary is None:p.error('primary required except with --accepted')
    if a.worker:
        b,=a.heights
        if a.exterior:assert b==2
        z=exterior(a.primary,target=a.target) if a.exterior else compute(a.primary,b,a.target,weak=a.weak,first_only=a.first_only)
        print(json.dumps(z),flush=True)
        if a.check:assert z['closed']
    else:
        _,_,_,_,es=build_child(a.primary,2)
        for b in a.heights or es:
            args=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.primary),str(b),'--worker','--target',a.target]
            if a.weak:args.append('--weak')
            if a.first_only:args.append('--first-only')
            if a.exterior:args.append('--exterior')
            if a.check:args.append('--check')
            try:subprocess.run(args,check=True,timeout=a.seconds)
            except subprocess.TimeoutExpired:
                if a.check:raise
                print(json.dumps(dict(scope=[12,60,P,a.primary,Q[a.primary],b],status='TIMEOUT')),flush=True)


if __name__=='__main__':main()
