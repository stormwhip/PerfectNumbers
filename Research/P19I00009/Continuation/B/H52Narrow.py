"""Exact h52 mandatory owner branches with per-branch peeled block authentication."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
from math import prod
from Mid import P,T,S,build,K,P6,P8,known,screen,reserve
from Scope import E,O,R
from H58Narrow import Q as STOCK
from Mixed60 import NOTE,abund
from TightBank import cost
from PrimeFilter import accepts
import Carrier as C

Q={**STOCK,10:153717609251,12:25745632823}
PADD={10:(23,5171),12:(13,25745632823)}
Q2ADD={6:(29,36541,52067,306377),8:(3,3,7,18253,21621577),10:(661,124869779),12:(1483,12923),
       14:(3,7,31,41,571,1291,32251,21621577,954221),16:(307,),18:(19,43283,6841),
       20:(3,7,7,29,36541,21621577,52067,306377),22:(47,252449,1700759)}


def setup(a,b):
    r,h,_=build(52,a);q=Q[a]
    assert O.owner_registry()(q) and R.C.valuation(E.state(r)[2],q)>0
    if a in (6,8):assert prod(P6 if a==6 else P8)==R.C.sigma(P,a)
    add=PADD.get(a,());assert all(O.owner_registry()(p) for p in add) and R.C.sigma(P,a)%prod(add)==0
    es=E.split(r,q);assert b in es;r[q]=b
    add2={2:(110832511819,213196498087),4:(5,25931,495624757571)}.get(b,()) if a==10 else () if a==12 else tuple(set(NOTE.get((a,b),())+K.get((a,b),())))
    if a==2:add2=tuple(set(add2+Q2ADD.get(b,())))
    assert all(O.owner_registry()(p) and R.C.sigma(q,b)%p==0 for p in add2)
    return r,tuple(set(h+add+add2)),q,es


def run(a,b,mode='carrier'):
    r,hs,q,es=setup(a,b);X,out,D=E.state(r);names=known(r,D,hs)
    sc=[12,52,P,a,q,b];fixed=any(e%2 for e in r.values())
    if abund(r,D,names)>2:return dict(scope=sc,closed=True,why='abundance')
    if not fixed:
        z=reserve(r,names)
        if z['closed']:return dict(scope=sc,why='reserve',**z)
    live=tuple(p for p in (T,S,P,q) if r[p]>R.C.valuation(out,p))
    ts=tuple(p for p in live if p not in ((P,q) if mode=='pair' else (q,) if mode in ('carrier','primary') else (P,) if mode=='latest' else ()))
    if fixed or mode in ('pair','primary','latest'):return dict(scope=sc,**screen(r,ts,hs,layer='first'))
    old=(C.V.cost,C.V.fermat)
    if mode=='tight':C.V.cost=cost;C.V.fermat=accepts
    try:
        z=C.output(r,ts,names);env,pairs,free,_,cuts=C.project(z)
        scan=[C.carrier(z,j,col,budget=350000) for j,col in enumerate(env)] if not free else []
        return dict(scope=sc,free=len(free),interior=len(z['interior']),named=len(z['named_open']),pairs=pairs,qcuts=cuts,
                    carriers=[{k:v for k,v in x.items() if k!='remaining'} for x in scan],
                    closed=not (free or z['interior'] or z['named_open'] or any(not x['complete'] or x['open'] for x in scan)))
    finally:C.V.cost,C.V.fermat=old


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('a',type=int,choices=Q);p.add_argument('b',type=int,nargs='*')
    p.add_argument('--mode',choices=('pair','primary','latest','carrier','tight'),default='carrier');p.add_argument('--seconds',type=int,default=50);p.add_argument('--worker',action='store_true');u=p.parse_args()
    if u.worker:
        b,=u.b;print(json.dumps(run(u.a,b,u.mode),sort_keys=True),flush=True);return
    r,_,_=build(52,u.a);q=Q[u.a];es=E.split(r,q);assert set(u.b)<=set(es)
    print(json.dumps(dict(scope=[12,52,P,u.a],secondary=q,spectrum=es),sort_keys=True),flush=True)
    for b in u.b or es:
        try:subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(u.a),str(b),'--worker','--mode',u.mode],check=True,timeout=u.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(scope=[12,52,P,u.a,q,b],status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(scope=[12,52,P,u.a,q,b],status='GUARD')),flush=True)


if __name__=='__main__':main()
