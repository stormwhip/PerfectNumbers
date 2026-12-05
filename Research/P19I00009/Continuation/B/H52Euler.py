"""Exact tertiary owner cuts under the fixed h52 Euler prime P1."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Narrow import *
from H58Fourth import registry,HERE

FACT={2:(19,373,114425992166053993),6:(4831,150474436393,733603839798750426499914213081072709663973408437)}
SPECTRA={2:list(range(2,27,2)),6:[2,4,6,8]}


def run3(b,c,mode='pair'):
    assert __debug__ and b in FACT
    r,hs,q,_=setup(1,b);stock=O.owner_registry();certificate=registry((HERE/'H52P1Prime.json',))
    old=O.owner_registry;O.owner_registry=lambda:lambda p:stock(p) or certificate(p)
    prev=(C.V.cost,C.V.fermat)
    try:
        fs=FACT[b];w=fs[-1]
        assert all(O.owner_registry()(p) for p in fs) and R.C.sigma(q,b)==prod(fs)
        assert R.C.valuation(E.state(r)[2],w)==1 and E.split(r,w)==SPECTRA[b] and c in SPECTRA[b]
        r[w]=c;X,out,D=E.state(r);hs=(*hs,*fs);sc=[12,52,P,1,q,b,w,c]
        if (b,c)==(2,4):
            peel=(3405977881,271514802512981);assert all(O.owner_registry()(p) for p in peel) and R.C.sigma(w,c)%prod(peel)==0
            hs=(*hs,*peel)
        if abund(r,D,known(r,D,hs))>2:return dict(scope=sc,closed=True,why='abundance')
        if mode.startswith('tight'):C.V.cost=cost;C.V.fermat=accepts
        ts=(T,S,*( () if mode=='pair' else (w,) if mode in ('own','tightown') else (q,) if mode in ('secondary','tightsecondary') else (q,w)))
        ts=tuple(p for p in ts if r[p]>R.C.valuation(out,p))
        return dict(scope=sc,**screen(r,ts,hs,layer='first'))
    finally:O.owner_registry=old;C.V.cost,C.V.fermat=prev


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('b',type=int,choices=FACT);p.add_argument('c',type=int,nargs='*');p.add_argument('--mode',choices=('pair','own','secondary','tightown','tightsecondary','tightboth'),default='pair');p.add_argument('--seconds',type=int,default=40);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:
        c,=a.c;print(json.dumps(run3(a.b,c,a.mode),sort_keys=True),flush=True);return
    for c in a.c or SPECTRA[a.b]:
        try:subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.b),str(c),'--mode',a.mode,'--worker'],check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(b=a.b,c=c,status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(b=a.b,c=c,status='GUARD')),flush=True)


if __name__=='__main__':main()
