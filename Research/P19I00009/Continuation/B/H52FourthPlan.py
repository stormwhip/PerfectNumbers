"""Price h52 P4/Q2 exact tertiary power of authenticated largest emitted factor."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Narrow import *

FACT=(1129,1597,63455983,1639195603,39565995230143,764129755702923013)
SPECTRUM=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21]


RFACT={2:(3,4651,10041402409,4167467843241083513479),
       4:(3881,82421,126541,47530591843693249718534823731,177207639430428802668190835671)}


def raw(c,mode='carrier',d=None,cert=None):
    assert __debug__
    r,hs,q,es=setup(4,2);w=FACT[-1]
    if cert is not None:
        stock=O.owner_registry();O.owner_registry=lambda:lambda p:stock(p) or cert(p)
    assert prod(FACT)==R.C.sigma(q,2) and all(O.owner_registry()(p) for p in FACT)
    assert E.split(r,w)==SPECTRUM and c in SPECTRUM
    r[w]=c;hs=(*hs,*FACT);sc=[12,52,P,4,q,2,w,c];v=None
    if c in RFACT:
        fs=RFACT[c];assert prod(fs)==R.C.sigma(w,c) and all(O.owner_registry()(p) for p in fs)
        hs=(*hs,*fs)
        if d is not None:
            v=fs[-1];ds=E.split(r,v);assert ds==list(range(2,{2:17,4:11}[c],2)) and d in ds
            r[v]=d;sc.extend((v,d))
    else:assert d is None
    X,out,D=E.state(r);names=known(r,D,hs);fixed=any(e%2 for e in r.values())
    if abund(r,D,names)>2:return dict(scope=sc,closed=True,why='abundance')
    if not fixed:
        z=reserve(r,names)
        if z['closed']:return dict(scope=sc,why='reserve',**z)
    ts=(T,S,*( () if mode=='pair' else (P,q) if mode=='tight' else (P,v or w) if mode=='own' else (P,)))
    ts=tuple(p for p in ts if r[p]>R.C.valuation(out,p))
    if fixed or mode=='pair':return dict(scope=sc,**screen(r,ts,hs,layer='first'))
    prev=(C.V.cost,C.V.fermat)
    if mode in ('tight','own'):C.V.cost,C.V.fermat=cost,accepts
    try:
        z=C.output(r,ts,names);env,pairs,free,_,cuts=C.project(z)
        scan=[C.carrier(z,j,col,budget=350000) for j,col in enumerate(env)] if not free else []
        return dict(scope=sc,free=len(free),interior=len(z['interior']),named=len(z['named_open']),pairs=pairs,qcuts=cuts,
                    carriers=[{k:v for k,v in x.items() if k!='remaining'} for x in scan],
                    closed=not (free or z['interior'] or z['named_open'] or any(not x['complete'] or x['open'] for x in scan)))
    finally:C.V.cost,C.V.fermat=prev


def run3(c,mode='carrier',d=None):
    if c not in RFACT:return raw(c,mode,d)
    from H58Fourth import registry,HERE
    from Mid import prep70
    prep70(2)
    stock=O.owner_registry;cert=registry((HERE/'H52P4Primes.json',))
    try:return raw(c,mode,d,cert)
    finally:O.owner_registry=stock


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('c',type=int,nargs='*');p.add_argument('--d',type=int);p.add_argument('--mode',choices=('pair','carrier','tight','own'),default='carrier');p.add_argument('--seconds',type=int,default=50);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:
        c,=a.c;print(json.dumps(run3(c,a.mode,a.d),sort_keys=True),flush=True);return
    for c in a.c or SPECTRUM:
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(c),'--mode',a.mode,'--worker']
        if a.d is not None:cmd+=['--d',str(a.d)]
        try:subprocess.run(cmd,check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(c=c,status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(c=c,status='GUARD')),flush=True)


if __name__=='__main__':main()
