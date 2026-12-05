"""Bounded h58 narrow exact owner casts; never substitute the fallback base owner."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Mid import P,build,K,P6,P8
from Scope import E,O,R
from Mixed60 import NOTE,abund
from Roles import T,S,known,screen
from H72V2High import reserve
import Carrier

Q={1:28476955709,2:40043070799,4:2381199103376877204150795161,6:P6[-1],8:P8[-1],10:17970716453}


def initial(a):
    r,hs,_=build(58,a);q=Q[a]
    assert O.owner_registry()(q) and R.C.valuation(E.state(r)[2],q)==1
    if a in (6,8):assert prod(P6 if a==6 else P8)==R.C.sigma(P,a)
    return r,hs,q,E.split(r,q)


def check(a,b,mode='carrier'):
    r,hints,q,es=initial(a);assert b in es
    add=NOTE.get((a,b),());assert all(O.owner_registry()(p) and R.C.sigma(q,b)%p==0 for p in add)
    if mode=='hints':
        add+=K.get((a,b),());assert all(O.owner_registry()(p) and R.C.sigma(q,b)%p==0 for p in add)
        mode='carrier'
    r[q]=b;_,out,D=E.state(r);hs=tuple(set(hints)|set(add));names=known(r,D,hs)
    info=dict(scope=[12,58,P,a,q,b])
    if abund(r,D,names)>2:return dict(info,closed=True,why='abundance')
    if a%2==b%2==0:
        z=reserve(r,names)
        if z['closed']:return dict(info,why='reserve',**z)
    ts=(T,S,*(() if mode=='pair' else (q,) if mode=='latest' else (P,)))
    ts=tuple(p for p in ts if r[p]>R.C.valuation(out,p))
    if mode!='carrier':return dict(info,**screen(r,ts,hs,layer='first'))
    z=Carrier.output(r,ts,names);env,pairs,free,n,cuts=Carrier.project(z)
    scan=[Carrier.carrier(z,j,col,budget=350000) for j,col in enumerate(env)] if not free else []
    return dict(info,free=len(free),interior=len(z['interior']),named=len(z['named_open']),pairs=pairs,qcuts=cuts,
                carriers=[{k:v for k,v in x.items() if k!='remaining'} for x in scan],
                closed=not (free or z['interior'] or z['named_open'] or any(not x['complete'] or x['open'] for x in scan)))


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('a',type=int,choices=Q);p.add_argument('b',type=int,nargs='*')
    p.add_argument('--mode',choices=('pair','primary','latest','carrier','hints'),default='carrier');p.add_argument('--seconds',type=int,default=30);p.add_argument('--worker',action='store_true');u=p.parse_args()
    if u.worker:
        b,=u.b;print(json.dumps(check(u.a,b,u.mode)),flush=True);return
    _,_,q,es=initial(u.a);assert set(u.b)<=set(es);print(json.dumps(dict(scope=[12,58,P,u.a],secondary=q,spectrum=es)),flush=True)
    for b in u.b or es:
        try:subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(u.a),str(b),'--worker','--mode',u.mode],check=True,timeout=u.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(scope=[12,58,P,u.a,q,b],status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(scope=[12,58,P,u.a,q,b],status='GUARD')),flush=True)


if __name__=='__main__':main()
