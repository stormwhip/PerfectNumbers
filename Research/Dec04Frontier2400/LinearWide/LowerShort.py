"""Exact re-entry below 10^550: new short windows using an exact emitter gate."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from math import gcd, isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parents[1]/'DualKeyBreakthrough2400'/'Theory')]
from OrderProof import A, B, C, P, S, X, blocked, small

Q = 10**550
L = X*A*C
FLOOR = max(max(A,C)+1, 6001, isqrt((3*B)//(2*L))+1)
LIMIT = 8003
ROUGH = 10**8+1


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def preconditions(strict_cap=Q):
    need(2*L*FLOOR**2>3*B and FLOOR>max(A,C,6000),'exterior emitter not excluded')
    need(strict_cap>FLOOR and ROUGH>2**26 and ROUGH**6000>B and gcd(A,C)==gcd(A*C,X)==1,'order and disjointness premises')
    # Cold certify the roughness actually spent by the blocked() predicate.
    for Z,ell,base in ((A,269,P),(C,103,S)):
        phi=(base**ell-1)//(base-1)
        need(Z>1 and Z%2 and phi%Z==0 and Z%ell!=0 and
             all(ell%d for d in range(2,isqrt(ell)+1)), 'cyclotomic order premise')
        need(all(Z%r for r in range(1+2*ell,ROUGH,2*ell)), 'rough support missed')
    need(all((A*C)%p for p in (31,3229)),'fixed base overlap')


def check(ij, strict_cap):
    i,j=ij; m=P**i*S**j; lower=2*m-1
    kmax=strict_cap//(2*m)
    if lower<FLOOR or not 1<=kmax<=LIMIT:
        raise ValueError('outside checked order or enumeration domain')
    count=0; first_open=None
    for k in range(1,kmax+1,2):
        if gcd(k,7*11*19*P*S)>1:
            continue
        q=2*m*k-1
        need(FLOOR<=q<strict_cap,'bad q endpoint')
        if any(q%p==0 for p in small) or pow(2,q-1,q)!=1:
            continue
        count+=1
        if not blocked(q):
            first_open=k;break
    return dict(ij=list(ij), kmax=kmax, fermat=count, first_open_k=first_open)


def replay(workers):
    preconditions()
    todo=[]
    for i in range(1,269):
        for j in range(1,102):
            m=P**i*S**j; lower=2*m-1
            if FLOOR<=lower<Q and Q//(2*m)<=LIMIT:
                todo.append((i,j))
    with ProcessPoolExecutor(workers) as ex:
        rows=list(ex.map(partial(check,strict_cap=Q),todo))
    residual=[r for r in rows if r['first_open_k'] is not None]
    return dict(strict_exp=550,minimum_q=str(FLOOR),last_k=LIMIT,rows=rows,
                closed=[r['ij'] for r in rows if r['first_open_k'] is None],
                unresolved=[r['ij'] for r in residual])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',default=3,type=int)
    p.add_argument('--record',action='store_true')
    a=p.parse_args(); data=replay(a.workers); path=HERE/'LowerShort550.json'
    if a.record:
        with path.open('x',encoding='ascii',newline='\n') as f:
            json.dump(data,f,indent=2,sort_keys=True);f.write('\n')
    else:
        need(data==json.loads(path.read_bytes()),'replay does not match pinned receipt')
    print(json.dumps({k:len(data[k]) for k in ('rows','closed','unresolved')}))
