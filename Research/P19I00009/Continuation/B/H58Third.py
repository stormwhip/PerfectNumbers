"""Exact h58 Q6 three-height large owner split and role-aware diagnostics."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Narrow import P,Q,K,initial,E,O,R,known,screen,Carrier,T,S
from Low70 import LARGE
from TightBank import cost
from PrimeFilter import accepts


def state(c):
    r,hs,q,es=initial(2);assert 6 in es
    fact=K[2,6];assert LARGE in fact and prod(fact)==R.C.sigma(q,6) and all(O.owner_registry()(p) for p in fact)
    r[q]=6;assert R.C.valuation(E.state(r)[2],LARGE)==1
    es=E.split(r,LARGE);assert es==[2,4,6] and c in es
    r[LARGE]=c;return r,(*hs,*fact),q,es


def run(c,mode):
    r,hs,q,es=state(c);sc=[12,58,P,2,q,6,LARGE,c]
    if mode=='price':return dict(scope=sc,**screen(r,(T,S,P),hs,layer='first'))
    X,out,D=E.state(r);ns=known(r,D,hs)
    old,oldf=Carrier.V.cost,Carrier.V.fermat
    targets=(T,S,P)
    if mode=='both':
        targets+=(q,);Carrier.V.cost,Carrier.V.fermat=cost,accepts
    try:z=Carrier.output(r,targets,ns)
    finally:Carrier.V.cost,Carrier.V.fermat=old,oldf
    env,ps,f,_,_=Carrier.project(z);done=[Carrier.carrier(z,j,g,budget=350000) for j,g in enumerate(env)]
    return dict(scope=sc,closed=not (f or z['interior'] or z['named_open'] or any(not x['complete'] or x['open'] for x in done)),
                free=len(f),named=len(z['named_open']),interior=len(z['interior']),pairs=ps,
                rows=[{k:v for k,v in x.items() if k!='remaining'} for x in done])


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('height',type=int,nargs='?',choices=(2,4,6));p.add_argument('--mode',choices=('price','primary','both'),default='primary');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.check:
        assert a.height is None
        z=[]
        for c,m in ((4,'primary'),(6,'price')):
            r=run(c,m);assert r['closed'];z.append(c);print(json.dumps(r,sort_keys=True),flush=True)
        print(json.dumps(dict(scope=[12,58,P,2,Q[2],6],closed=False,tertiary_owner=LARGE,
                              tertiary_closed=z,tertiary_remaining=[2],prior_required='Part58V2.py --check'),sort_keys=True),flush=True)
    else:
        assert a.height is not None
        print(json.dumps(run(a.height,a.mode),sort_keys=True),flush=True)


if __name__=='__main__':main()
