"""Exact h48 primary quartic and next compulsory owner's square."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48Nested import initial,run,P,Q,E,O,R,T,S,SHORT,F,K,known,screen,abund,project,carrier,output,cost,accepts,Roles,reserve
from Scope import registry
RFACT={2:(3,4651,10041402409,4167467843241083513479),
       4:(3881,82421,126541,47530591843693249718534823731,177207639430428802668190835671)}


def tertiary(c,variant='both'):
    r,q,es=initial(4);assert 2 in es
    r[q]=2; f=K[4,2]; m=f[-1]; assert prod(f)==R.C.sigma(q,2) and all(O.owner_registry()(x) for x in f)
    ax=E.split(r,m)
    if c is None:return m,ax
    assert c in ax;r[m]=c;_,out,D=E.state(r)
    f1=RFACT.get(c,());oldr=O.owner_registry();add=registry((HERE/'H52P4Primes.json',));O.owner_registry=lambda:lambda x:oldr(x) or add(x)
    if f1:assert prod(f1)==R.C.sigma(m,c) and all(O.owner_registry()(t) for t in f1)
    hs=(*SHORT,378869,*F[4],*f,*f1); n=known(r,D,hs); k=[12,48,P,4,q,2,m,c]
    a=abund(r,D,n)
    if a>2:return dict(scope=k,closed=True,why='abundance')
    if c%2==0 and (z:=reserve(r,n))['closed']:return dict(scope=k,**z)
    tail={'both':(P,m),'latest':(m,),'old':(P,q),'full':(q,m)}[variant]
    ts=(T,S,*[q0 for q0 in tail if r[q0]>R.C.valuation(out,q0)])
    old,of=Roles.V.cost,Roles.V.fermat;Roles.V.cost,Roles.V.fermat=cost,accepts
    try:
        z=screen(r,ts,hs,layer='first')
        if z['closed'] or c%2:return dict(scope=k,**z)
        z0=cost(r,ts,n,details=True)
        if z0 is None or z0[0]<=R.B*z0[1]:return dict(scope=k,**z)
        d=output(r,ts,n)
    finally:Roles.V.cost,Roles.V.fermat=old,of
    env,pairs,f,_,_=project(d);left={x:len(y) for x,y in (('free',f),('interior',d['interior']),('named',d['named_open']))};o=[]
    if not any(left.values()):o=[carrier(d,i,w,budget=350000) for i,w in enumerate(env) if w]
    return dict(scope=k,targets=ts,**left,pairs=pairs,floor=z['floor'],closed=not any(left.values()) and all(obj['complete'] and not obj['open'] for obj in o),
                carriers=[(obj['complete'],obj['open'],obj['stats']) for obj in o])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('c',type=int,nargs='*');p.add_argument('--variant',choices=('both','latest','old','full'),default='both');p.add_argument('--worker',action='store_true');p.add_argument('--seconds',type=int,default=45);a=p.parse_args()
    if a.worker:
        c,=a.c;print(json.dumps(tertiary(c,a.variant),sort_keys=True),flush=True)
    else:
        m,ax=tertiary(None);print(json.dumps(dict(owner=m,axis=ax)),flush=True)
        for c in a.c or ax:
            cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(c),'--worker','--variant',a.variant]
            try:subprocess.run(cmd,check=True,timeout=a.seconds)
            except subprocess.TimeoutExpired:print(json.dumps(dict(height=c,status='TIMEOUT')),flush=True)
