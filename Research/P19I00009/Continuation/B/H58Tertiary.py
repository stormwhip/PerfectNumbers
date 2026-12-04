"""Exact h58 low tertiary branch transfer from the h60 pricing engine."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Tertiary60 as A
from H58Narrow import initial as base,P,Q,K,E,O,R
from TightBank import cost
from PrimeFilter import accepts


def initial(b):
    r,hs,q,es=base(2);assert q==Q[2] and b in (2,4,8) and b in es
    vals=K[2,b];assert all(O.owner_registry()(f) and R.C.sigma(q,b)%f==0 for f in vals)
    p=A.C[b];r[q]=b
    assert O.owner_registry()(p) and R.C.valuation(E.state(r)[2],p)==1
    return r,tuple(set(hs)|set(vals)),p,E.split(r,p)


def run(b,c,mode):
    saved,rg,output,pr,ft=A.initial,O.owner_registry,A.Carrier.output,A.Carrier.V.cost,A.Carrier.V.fermat
    A.initial=initial
    if mode=='tight':
        A.Carrier.output=lambda r,t,n:output(r,(*t,Q[2]),n)
        A.Carrier.V.cost,A.Carrier.V.fermat=cost,accepts
    try:z=A.verify(b,c,'carrier' if mode=='tight' else mode)
    finally:A.initial,O.owner_registry,A.Carrier.output,A.Carrier.V.cost,A.Carrier.V.fermat=saved,rg,output,pr,ft
    old=[12,60,P,2,Q[2],b,A.C[b],c];assert z['scope']==old
    z['scope']=[12,58,*old[2:]];return z


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('secondary',type=int,choices=(2,4,8));p.add_argument('tertiary',type=int,nargs='*')
    p.add_argument('--seconds',type=int,default=45);p.add_argument('--mode',choices=('weak','pair','primary','third','both','carrier','tight'),default='primary')
    p.add_argument('--worker',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.worker:
        c,=a.tertiary;v=run(a.secondary,c,a.mode);print(json.dumps(v,sort_keys=True),flush=True)
        if a.check:assert v['closed']
        return
    _,_,r,es=initial(a.secondary);assert set(a.tertiary)<=set(es)
    print(json.dumps(dict(scope=[12,58,P,2,Q[2],a.secondary],tertiary_owner=r,spectrum=es)),flush=True)
    for c in a.tertiary or es:
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.secondary),str(c),'--mode',a.mode,'--worker']
        if a.check:cmd.append('--check')
        try:subprocess.run(cmd,check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:
            if a.check:raise
            print(json.dumps(dict(scope=[12,58,P,2,Q[2],a.secondary,r,c],status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:
            if a.check:raise
            print(json.dumps(dict(scope=[12,58,P,2,Q[2],a.secondary,r,c],status='GUARD')),flush=True)


if __name__=='__main__':main()
