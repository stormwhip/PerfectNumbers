"""Exact owner/anonymous pricing on pinned historical h38 prefixes, ignoring bans."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
from time import monotonic
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import E,O,R,h38_frozen,registry
from Roles import known,T,S
from Mixed60 import abund
from PrimeFilter import accepts
import Carrier as C
import ManyTargets as V
import TightBank


OWNERS=(1922507159,17970716453,40043070799,854308671269,323382274313407144048000796065811867181823)


def authenticated_extra():
    # The historical sizes packet supplies candidate labels and ECPP proofs,
    # but each used label is tested again for divisibility and primality.
    from Scope import P19
    path=P19/'E/H38Sizes.json'
    z=json.loads(path.read_bytes());pool={p for row in z['rows'].values() for p in row['factors']}
    pool.update((3943,174721,76831,46751,88843,6841,12923))
    return registry((path,)),pool


def state(i,extra=False):
    auth,pool=authenticated_extra() if extra else (registry(),())
    O.owner_registry=lambda:auth
    x,r,_=next(z for z in h38_frozen() if z[0]['row']==i)
    _,out,D=E.state(r)
    return x,r,known(r,D,(*OWNERS,*pool)),[p for p,e in r.items() if p not in (19,T,S) and e>R.C.valuation(out,p)]


def evidence(i,more,*,run=False,budget=2000000,extra=False,child=None,paid=False):
    x,r,n,live=state(i,extra)
    ts=(T,S,*more);assert set(more)<=set(live) or child is not None
    sc=dict(scope=[12,38],row=i,targets=ts,closed=False)
    if child is not None:
        q,e=child;assert q in n and e in E.split(r,q);r={**r,q:e};sc['child']=[q,e]
        if paid:
            from math import prod
            from Scope import P19
            assert i==45627 and q==214235969289761221171 and e==2
            auth=registry((P19/'E/H38Sizes.json',Path(__file__).with_name('H38LastPrimes.json')));O.owner_registry=lambda:auth
            factors=(3,16033,65629,14539616223608824460873203462603)
            assert all(auth(p) for p in factors) and R.C.sigma(q,e)==prod(factors)
            n=(*n,*factors)
        _,out,D=E.state(r);n=known(r,D,n);ts=tuple(p for p in ts if r[p]>R.C.valuation(out,p));sc['targets']=ts
        if abund(r,D,n)>2:return dict(sc,closed=True,why='abundance')
    old_fermat=V.fermat
    try:
        if extra:V.fermat=accepts
        z=TightBank.cost(r,ts,n,details=True)
    finally:V.fermat=old_fermat
    if any(e%2 for e in r.values()):
        if z is None:return dict(sc,guard='owner_options')
        raw,worst,_,_,gaps=z
        return dict(sc,closed=raw>R.B,floor=len(str(int(raw)))-1,gaps=gaps,why='fixed_euler')
    if z is None:return dict(sc,guard='owner_options')
    raw,worst,_,_,gaps=z
    if raw<=R.B*worst:return dict(sc,floor=len(str(int(raw/worst)))-1,guard='nonlinear')
    sc.update(floor=len(str(int(raw/worst)))-1,gaps=gaps)
    if not run:return sc
    old=V.cost
    def memo(rr,t,o=(),*,details=False):
        assert rr==r and t==ts and set(o)==set(n) and details
        return z
    V.cost=memo
    try:d=C.output(r,ts,n)
    finally:V.cost=old
    env,pairs,free,_,cuts=C.project(d)
    ks=dict(sc,pairs=pairs,free=len(free),named=len(d['named_open']),interior=len(d['interior']),qcuts=cuts)
    if not free and not d['named_open'] and not d['interior']:
        a=[C.carrier(d,j,one,budget=budget) for j,one in enumerate(env)]
        ks.update(closed=all(v['complete'] and not v['open'] for v in a),carriers=[{k:w for k,w in v.items() if k!='remaining'} for v in a])
    return ks


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('rows',type=int,nargs='+');p.add_argument('--index',type=int,nargs='+');p.add_argument('--arity',type=int,default=1);p.add_argument('--run',action='store_true');p.add_argument('--extra',action='store_true');p.add_argument('--child',nargs=2,type=int);p.add_argument('--child-target',action='store_true');p.add_argument('--paid',action='store_true');a=p.parse_args()
    for row in a.rows:
        _,_,_,live=state(row);start=monotonic()
        items=[tuple(live[i] for i in a.index)] if a.index is not None else combinations(live,a.arity)
        for extra in items:
            if a.child_target:extra=(*extra,a.child[0])
            print(json.dumps(evidence(row,extra,run=a.run,extra=a.extra,child=a.child,paid=a.paid),sort_keys=True),flush=True)
        print(f'{row}: {monotonic()-start:.3f}s',file=sys.stderr,flush=True)
