"""Exact h48 primary-one fixed-Euler closure lanes."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48Nested import initial,run,P,E,O,R,T,S,SHORT,MORE,cost,accepts,Roles,known,screen,abund

Q6=(4831,150474436393,733603839798750426499914213081072709663973408437)
Q2=(19,373,114425992166053993)


def third(b,c):
    r,q,es=initial(1);assert b in es and b in (2,6)
    z=Q2 if b==2 else Q6;g=z[-1];rg=O.owner_registry()
    assert prod(z)==R.C.sigma(q,b) and all(rg(t) for t in z)
    r[q]=b; _,_,D=E.state(r);assert D%g==0
    xs=E.split(r,g)
    if c is None:return g,xs
    assert c in xs;r[g]=c;_,out,D=E.state(r)
    hints=(*SHORT,378869,*MORE[1],*z);n=known(r,D,hints);k=[12,48,P,1,q,b,g,c]
    v=abund(r,D,n)
    if v>2:return dict(scope=k,closed=True,kind='abundance')
    targets=tuple(q for q in (T,S,g) if r[q]>R.C.valuation(out,q))
    old,oldf=Roles.V.cost,Roles.V.fermat;Roles.V.cost,Roles.V.fermat=cost,accepts
    try:return dict(scope=k,**screen(r,targets,hints,layer='first'))
    finally:Roles.V.cost,Roles.V.fermat=old,oldf


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('b',type=int,choices=(2,6));p.add_argument('cs',type=int,nargs='*');p.add_argument('--worker',action='store_true');p.add_argument('--seconds',type=int,default=52);a=p.parse_args()
    if a.worker:
        c,=a.cs;print(json.dumps(third(a.b,c),sort_keys=True),flush=True)
    else:
        g,es=third(a.b,None);print(json.dumps(dict(owner=g,axis=es),sort_keys=True),flush=True)
        for c in a.cs or es:
            cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.b),str(c),'--worker']
            try:subprocess.run(cmd,check=True,timeout=a.seconds)
            except subprocess.TimeoutExpired:print(json.dumps(dict(height=c,status='TIMEOUT')),flush=True)
