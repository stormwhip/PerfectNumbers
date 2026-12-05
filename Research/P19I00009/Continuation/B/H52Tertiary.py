"""Exact h52 secondary-child expansions with authenticated branch-specific owners."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H52Narrow as B
from H52Narrow import E,O,R,P,T,S,C,known,prod,abund,reserve,screen,cost,accepts
from Tertiary60 import C as STOCK,FACT as HINTS
from Low70 import LARGE

Q14=(3,7,31,41,571,1291,32251,21621577,954221,33306941,3531409562053,1973499616798736848621,8967195732394154527563421320446213738039171822219873450489031975074336824101241)
Q6R2=(67,1567,3522360943,160826111864608800842452315536807187081883703445182862910618643433993501993696039)
Q4R2=(3,7,92564779610839,2003590789724758156981804477)
Q4R4=(5,573851,455702047968679661,11601070289622808976739392836231086351285379993968110911084231)
R4PEELS={8:(3,3,7,19),10:(23,1607,22573)}
Q4W2=(3,7,181,181,523,1327,87223,795168181,121221313020910547223800268589)
R2W2=(3,7,6059773,9193025609099077,1783745703410531807773)
R4W2=(3,7,37,1829119,18582299755204921664728544255772871)
FIFTH={(2,2):[1,2,4,5,6,8,9,10,12,13,14,16,17],(8,2):[1,2,4,5,6,8,9,10,12,13,14],(2,4):[2,4,6,8,10]}
OWNER={**STOCK,6:LARGE,14:Q14[-1]}
SPEC={2:[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34],
      4:[1,2,4,5,6,8,9,10,12,13,14,16,17,18],6:[2,4,6,8],
      8:[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29],14:[1,2,4]}


def run(b,c,mode='carrier',d=None,u=None,sixth=None):
    assert u is None or ((b,c) in FIFTH and d==2)
    assert sixth is None or (b in (2,8) and c==d==u==2)
    assert __debug__ and b in OWNER
    r,h,q,es=B.setup(2,b);w=OWNER[b];old=O.owner_registry
    from H58Fourth import NEW, SPEC as UPPER,registry,HERE
    deep={(2,2):list(range(2,19,2)),(2,4):list(range(2,17,2)),(2,6):[1,2,4,5,6,8],(2,8):[1,2,4,5,6],
          (8,2):list(range(2,15,2)),(8,4):list(range(2,15,2)),(8,6):[1,2,4,5,6],(8,8):[1,2,4],
          (4,2):[1,2,4,5,6,8,9,10,12,13,14],(2,10):[2]}
    fixture='H52Q14Prime.json' if b==14 else {(6,2):'H52Q6Prime.json',(4,4):'H52Q4R4Prime.json',(4,2):'H58LowFourthPrimes.json'}.get((b,c))
    nested=()
    if d is not None or (b,c) in ((8,6),(8,4),(8,2)):
        assert (b,c) in deep
        if b==4:nested=Q4R2
        elif c==10:nested=(R.C.sigma(w,c),);fixture='H58R10Prime.json'
        elif c==4:nested=UPPER[2][1];fixture='H58LowFourthPrimes.json'
        else:nested,fixture=NEW[c]
    if fixture:
        from H58Fourth import registry,HERE
        paths=(HERE/fixture,)
        extra={(4,2,2):'H52Q4W2Prime.json',(2,2,2):'H58FifthPrimes.json',(8,2,2):'H58FifthPrimes.json'}.get((b,c,d))
        if not extra and u is not None:extra='H58FifthPrimes.json'
        if extra:paths=(*paths,HERE/extra)
        if sixth is not None:paths=(*paths,HERE/'H58SixthPrime.json')
        g=registry(paths);stock=O.owner_registry();O.owner_registry=lambda:lambda p:stock(p) or g(p)
        if b==14:
            assert all(O.owner_registry()(p) for p in Q14) and prod(Q14)==R.C.sigma(q,b)
            h=(*h,*Q14)
    assert O.owner_registry()(w) and R.C.valuation(E.state(r)[2],w)==1
    assert E.split(r,w)==SPEC[b] and c in SPEC[b]
    if b==6:assert prod(B.K[2,6])==R.C.sigma(q,b)
    full={(6,2):Q6R2,(4,4):Q4R4,(4,2):Q4R2}
    if nested:full[b,c]=nested
    add=full.get((b,c),HINTS.get(w,{}).get(c,()));sig=R.C.sigma(w,c)
    if b==4:add=(*add,*R4PEELS.get(c,()))
    if (b,c) in full:assert sig==prod(add)
    # Promote the historical independently verifiable Pocklington prime only when used.
    from Tertiary60 import N,W
    reg=O.owner_registry()
    if N in add:
        from math import gcd
        f=prod(W);assert all(reg(p) for p in W) and (N-1)%f==0 and f*f>N
        assert all(any(pow(a,N-1,N)==1 and gcd(pow(a,(N-1)//p,N)-1,N)==1 for a in range(2,12)) for p in W)
        O.owner_registry=lambda:lambda p:reg(p) or p==N
    prev=(C.V.cost,C.V.fermat)
    try:
        assert all(O.owner_registry()(p) for p in add) and sig%prod(add)==0
        r[w]=c;h=(*h,*add);sc=[12,52,P,2,q,b,w,c];v=None
        if d is not None:
            v=nested[-1];assert R.C.valuation(E.state(r)[2],v)==1 and E.split(r,v)==deep[b,c] and d in deep[b,c]
            r[v]=d;sc.extend((v,d))
            next_fs={(4,2,2):Q4W2,(2,2,2):R2W2,(8,2,2):R2W2}.get((b,c,d),())
            if (b,c)==(2,4) and u is not None:next_fs=R4W2
            if next_fs:
                assert all(O.owner_registry()(p) for p in next_fs) and R.C.sigma(v,d)==prod(next_fs)
                h=(*h,*next_fs)
            if u is not None:
                f=next_fs[-1];assert R.C.valuation(E.state(r)[2],f)==1 and E.split(r,f)==FIFTH[b,c] and u in FIFTH[b,c]
                r[f]=u;sc.extend((f,u))
                if sixth is not None:
                    from H58Fifth import SIXTH_FACT
                    sx=SIXTH_FACT[-1];assert prod(SIXTH_FACT)==R.C.sigma(f,u) and all(O.owner_registry()(p) for p in SIXTH_FACT)
                    assert R.C.valuation(E.state(r)[2],sx)==1 and E.split(r,sx)==list(range(2,13 if b==2 else 11,2))
                    assert sixth in E.split(r,sx);r[sx]=sixth;sc.extend((sx,sixth));h=(*h,*SIXTH_FACT)
            if b in (2,8) and c==2 and d==6 and mode=='fourth':
                peel=99961;assert O.owner_registry()(peel) and R.C.sigma(v,d)%peel==0
                h=(*h,peel)
        X,out,D=E.state(r);names=known(r,D,h);fixed=any(e%2 for e in r.values())
        if abund(r,D,names)>2:return dict(scope=sc,closed=True,why='abundance')
        if not fixed:
            z=reserve(r,names)
            if z['closed']:return dict(scope=sc,why='reserve',**z)
        ts=(T,S,*( () if mode=='pair' else (P,q) if mode=='tight' else (P,w) if mode=='own' else (P,v) if mode=='fourth' else (P,f) if mode=='fifth' else (P,)))
        ts=tuple(p for p in ts if r[p]>R.C.valuation(out,p))
        if mode in ('tight','own','fourth','fifth'):C.V.cost,C.V.fermat=cost,accepts
        if fixed or mode in ('pair','primary'):return dict(scope=sc,**screen(r,ts,h,layer='first'))
        z=C.output(r,ts,names);env,pairs,free,_,cuts=C.project(z)
        scan=[C.carrier(z,j,col,budget=350000) for j,col in enumerate(env)] if not free else []
        return dict(scope=sc,free=len(free),interior=len(z['interior']),named=len(z['named_open']),pairs=pairs,qcuts=cuts,
                    carriers=[{k:v for k,v in x.items() if k!='remaining'} for x in scan],
                    closed=not (free or z['interior'] or z['named_open'] or any(not x['complete'] or x['open'] for x in scan)))
    finally:O.owner_registry=old;C.V.cost,C.V.fermat=prev


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('b',type=int,choices=SPEC);p.add_argument('c',type=int,nargs='*');p.add_argument('--d',type=int);p.add_argument('--u',type=int);p.add_argument('--sixth',type=int);p.add_argument('--mode',choices=('pair','primary','carrier','tight','own','fourth','fifth'),default='carrier');p.add_argument('--seconds',type=int,default=52);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:
        c,=a.c;print(json.dumps(run(a.b,c,a.mode,a.d,a.u,a.sixth),sort_keys=True),flush=True);return
    for c in a.c or SPEC[a.b]:
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.b),str(c),'--mode',a.mode,'--worker']
        if a.d is not None:cmd+=['--d',str(a.d)]
        if a.u is not None:cmd+=['--u',str(a.u)]
        if a.sixth is not None:cmd+=['--sixth',str(a.sixth)]
        try:subprocess.run(cmd,check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(b=a.b,c=c,status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(b=a.b,c=c,status='GUARD')),flush=True)


if __name__=='__main__':main()
