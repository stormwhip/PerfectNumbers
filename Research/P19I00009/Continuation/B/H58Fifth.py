"""Authenticated short fifth-owner split at h58 sole Q2 tertiary R4 fourth W2."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H58Fourth import initial,P,Q,A,E,O,R,registry,T,S,known,screen,reserve,cost,accepts

FACT=(3,7,37,1829119,18582299755204921664728544255772871)
FACT2=(3,7,6059773,9193025609099077,1783745703410531807773)


SIXTH_FACT=(3,66523,823184669941,19367587416434482156091707)


def fifth(d,mode='carrier',rheight=4,sixth=None):
    oldC,oldF,oldO=A.Carrier.V.cost,A.Carrier.V.fermat,O.owner_registry
    try:
        assert rheight in (2,4)
        if rheight==4:r,hs,w,es=initial(2);fact=FACT;paths=(HERE/'H58FifthPrimes.json',)
        else:
            from H58Fourth import ancestor,check_new,NEW
            r,hs,p,_=ancestor(2);w,es=check_new(2);r[p]=2;hs=(*hs,*NEW[2][0])
            fact=FACT2;paths=(HERE/'H58FifthPrimes.json',HERE/'H58R8Primes.json')
        assert 2 in es
        assert sixth is None or (rheight==d==2)
        reg=O.owner_registry();proof=registry(paths if sixth is None else (*paths,HERE/'H58SixthPrime.json'));full=lambda p:reg(p) or proof(p)
        assert all(full(p) for p in fact) and prod(fact)==R.C.sigma(w,2)
        O.owner_registry=lambda:full
        r[w]=2;f=fact[-1];assert R.C.valuation(E.state(r)[2],f)==1
        es=E.split(r,f);assert d in es
        h=r[S];assert h in (58,60)
        expected=[2,4,6,8] if rheight==4 else [1,2,4,5,6,8,9,10,12,13,14]+([16] if h==58 else [])
        assert es==expected
        r[f]=d;hs=(*hs,*fact);sc=[12,58,P,2,Q[2],2,A.C[2],rheight,w,2,f,d]
        if sixth is not None:
            h=SIXTH_FACT[-1];assert all(full(p) for p in SIXTH_FACT) and prod(SIXTH_FACT)==R.C.sigma(f,d)
            assert R.C.valuation(E.state(r)[2],h)==1
            es=E.split(r,h);assert es==[2,4,6,8,10,12] and sixth in es
            r[h]=sixth;hs=(*hs,*SIXTH_FACT);sc.extend((h,sixth));f=h
        X,out,D=E.state(r);names=known(r,D,hs)
        if A.abund(r,D,names)>2:return dict(scope=sc,closed=True,why='abundance')
        if d%2:return dict(scope=sc,**screen(r,(T,S),hs,layer='first'))
        rs=reserve(r,names)
        if rs['closed']:return dict(scope=sc,why='reserve',**rs)
        ts=(T,S,P);C=A.Carrier
        if mode in ('tight','own'):
            ts+=(Q[2] if mode=='tight' else f,);C.V.cost,C.V.fermat=cost,accepts
        z=C.output(r,ts,names);env,ps,free,_,cuts=C.project(z)
        arcs=[C.carrier(z,j,g,budget=350000) for j,g in enumerate(env)] if not free else []
        return dict(scope=sc,closed=not(free or z['named_open'] or z['interior'] or any(x['open'] or not x['complete'] for x in arcs)),
                    free=len(free),named=len(z['named_open']),interior=len(z['interior']),pairs=ps,qcuts=cuts,
                    carriers=[{k:v for k,v in x.items() if k!='remaining'} for x in arcs])
    finally:A.Carrier.V.cost,A.Carrier.V.fermat,O.owner_registry=oldC,oldF,oldO


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('h',type=int,nargs='+');p.add_argument('--r',type=int,choices=(2,4),default=4);p.add_argument('--sixth',action='store_true');p.add_argument('--mode',choices=('carrier','tight','own'),default='carrier');p.add_argument('--seconds',type=int,default=45);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:
        e,=a.h;print(json.dumps(fifth(2 if a.sixth else e,a.mode,a.r,e if a.sixth else None),sort_keys=True),flush=True);return
    for e in a.h:
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(e),'--mode',a.mode,'--r',str(a.r),'--worker']
        if a.sixth:cmd.append('--sixth')
        try:subprocess.run(cmd,check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(exponent=e,status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(exponent=e,status='GUARD')),flush=True)


if __name__=='__main__':main()
