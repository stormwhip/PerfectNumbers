"""Exact fourth-owner splits in two h58 low tertiary leaves with verified full sigma."""
from argparse import ArgumentParser
from pathlib import Path
from math import gcd,prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H58Tertiary import initial as ancestor, P,Q,E,O,R,A
from Scope import registry
from Roles import T,S,known,screen
from H72V2High import reserve
from TightBank import cost
from PrimeFilter import accepts

SPEC={2:(4,(38371,305761,232571,11090991332131,5139030800958085467391),[2,4,6,8,10,12,14,16]),
      4:(2,(3,7,92564779610839,2003590789724758156981804477),[1,2,4,5,6,8,9,10,12])}

NEW={2:((3,7,13,A.N),'H58R8Primes.json'),6:((298212800939509,362777293505131,17927599992695293012731085413530644227188758717),'H58R6Prime.json'),
     8:((3,3,7,13,1702369,641314693,45680782032831108670831,592164522776824104838321676174832604364194603135337243700457),'H58R8Primes.json')}


def check_new(c):
    r,hs,p,es=ancestor(2);assert c in NEW and c in es
    fact,name=NEW[c];g=registry((HERE/name,));old=O.owner_registry;stock=old();reg=lambda n:stock(n) or g(n)
    assert all(reg(x) for x in fact) and prod(fact)==R.C.sigma(p,c)
    O.owner_registry=lambda:reg
    try:
        r[p]=c;f=fact[-1];assert R.C.valuation(E.state(r)[2],f)==1
        return f,E.split(r,f)
    finally:O.owner_registry=old


def initial(b):
    r,hs,p,es=ancestor(b);c,fact,expected=SPEC[b];assert c in es
    old=O.owner_registry();g=registry((HERE/'H58LowFourthPrimes.json',));reg=lambda n:old(n) or g(n)
    assert all(reg(n) for n in fact) and prod(fact)==R.C.sigma(p,c)
    r[p]=c;f=fact[-1]
    O.owner_registry=lambda:reg
    assert R.C.valuation(E.state(r)[2],f)==1 and E.split(r,f)==expected
    return r,(*hs,*fact),f,expected


def verify(b,d,mode,tertiary=None):
    saved=A.Carrier.V.cost,A.Carrier.V.fermat,O.owner_registry
    try:
        if tertiary is None:
            r,hs,f,es=initial(b);c=SPEC[b][0]
        else:
            assert b==2;c=tertiary;f,es=check_new(c);r,hs,p,_=ancestor(b)
            fact,name=NEW[c];stock=O.owner_registry();g=registry((HERE/name,));O.owner_registry=lambda:lambda n:stock(n) or g(n)
            r[p]=c;hs=(*hs,*fact)
        assert d in es;r[f]=d
        X,out,D=E.state(r);names=known(r,D,hs);sc=[12,58,P,2,Q[2],b,A.C[b],c,f,d]
        if A.abund(r,D,names)>2:return dict(scope=sc,closed=True,why='abundance')
        if not any(e%2 for e in r.values()):
            z=reserve(r,names)
            if z['closed']:return dict(scope=sc,why='reserve',**z)
        if mode=='own':
            add=99961;assert b==2 and c==2 and d==6 and O.owner_registry()(add) and R.C.sigma(f,d)%add==0
            hs=(*hs,add);names=known(r,D,hs)
        ts={'pair':(T,S),'primary':(T,S,P),'carrier':(T,S,P),'tight':(T,S,P,Q[2]),'tertiary':(T,S,P,A.C[b]),'own':(T,S,P,f)}[mode]
        ts=tuple(p for p in ts if r[p]>R.C.valuation(out,p));C=A.Carrier
        if mode in ('tight','tertiary','own'):C.V.cost,C.V.fermat=cost,accepts
        if mode in ('pair','primary'):return dict(scope=sc,**screen(r,ts,hs,layer='first'))
        z=C.output(r,ts,names);env,ps,frees,_,cuts=C.project(z)
        scans=[C.carrier(z,j,g,budget=350000) for j,g in enumerate(env)] if not frees else []
        return dict(scope=sc,closed=not(frees or z['named_open'] or z['interior'] or any(x['open'] or not x['complete'] for x in scans)),
                    free=len(frees),named=len(z['named_open']),interior=len(z['interior']),pairs=ps,qcuts=cuts,
                    carriers=[{k:v for k,v in x.items() if k!='remaining'} for x in scans])
    finally:A.Carrier.V.cost,A.Carrier.V.fermat,O.owner_registry=saved


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('b',type=int,choices=SPEC);p.add_argument('d',type=int,nargs='*')
    p.add_argument('--mode',choices=('pair','primary','carrier','tight','tertiary','own'),default='primary');p.add_argument('--seconds',type=int,default=35);p.add_argument('--worker',action='store_true')
    p.add_argument('--new',type=int,choices=NEW);a=p.parse_args()
    if a.worker:
        d,=a.d;print(json.dumps(verify(a.b,d,a.mode,a.new),sort_keys=True),flush=True);return
    if a.new is None:_,_,f,es=initial(a.b)
    else:
        assert a.b==2;f,es=check_new(a.new)
    assert set(a.d)<=set(es);print(json.dumps(dict(q=a.b,tertiary=a.new,fourth=f,spectrum=es)),flush=True)
    for d in a.d or es:
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.b),str(d),'--mode',a.mode,'--worker']
        if a.new is not None:cmd+=['--new',str(a.new)]
        try:subprocess.run(cmd,check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(q=a.b,exponent=d,status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(q=a.b,exponent=d,status='GUARD')),flush=True)


if __name__=='__main__':main()
