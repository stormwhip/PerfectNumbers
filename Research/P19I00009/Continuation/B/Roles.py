"""Scoped exact role screen: no prime is assumed from a cofactor or a hint."""
from collections import Counter
from itertools import product
from math import gcd, lcm, prod
from fractions import Fraction
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from Scope import BASE, E, O, R, domain, h70_rows, h38_frozen, registry, seed
from Emitter78 import HINTS, parity_floor
from H70 import EXTRA
from H72V2Child2Phi13Lift import match_count
from H72V4Named import compute as exterior_named
from H72V4Free import compute as exterior_free
from H72V4Carrier import compute as exterior_carrier
from Linear import crt, divisors, part
import ManyTargets as V

B = R.B
T, S = R.T, R.SECOND[12]


def known(rows, D, extra=()):
    rg = O.owner_registry()
    pool = {*O.primes(3000), *HINTS, *EXTRA, *extra}
    return tuple(sorted(p for p in pool if D%p == 0 and rg(p)))


def peeled(rows, D, names):
    D0 = D // prod(p**R.C.valuation(D,p) for p in names)
    blocks = tuple((p,d,z) for p,e in rows.items() for d in divisors(e+1)[1:]
                   if (z:=gcd(part(p,d),D0)) > 1)
    if prod(z for _,_,z in blocks)!=D0 or any(gcd(z,w)!=1 for j,(_,_,z) in enumerate(blocks) for _,_,w in blocks[j+1:]):
        return None
    return blocks


def interior(D, blocks, coords):
    keep=[]; stats=[]
    for ix,(p,d,Z) in enumerate(blocks):
        ct=Counter();stats.append(ct); A=lcm(4,d)
        exceptional=[q for q in divisors(d)[1:] if q%4==1 and Z%q==0 and D%(q*q)!=0
                     and O.owner_registry()(q)]
        for ids,M,low,hi in coords:
            for q in exceptional:
                if low<=q<=hi and (q+1)%M==0:
                    keep.append((ix,ids,q,q,1,1,1));ct['ramified']+=1
            m=lcm(M,A);qr=crt(-1,M,1,A);cr=crt(-Z,M,Z,A)
            if qr is None or cr is None:continue
            l=qr+((low-qr+m-1)//m)*m
            u=qr+((min(hi,Z)-qr)//m)*m
            if l>u:continue
            for _ in range(4):
                cl=cr+(((Z+u-1)//u-cr+m-1)//m)*m
                ch=cr+((Z//l-cr)//m)*m
                if cl>ch:break
                assert cl>0
                l=max(l,qr+(((Z+ch-1)//ch-qr+m-1)//m)*m)
                u=min(u,qr+((Z//cl-qr)//m)*m)
                if l>u:break
            else:
                ct['reciprocal_windows']+=1
                if match_count(Z,l,u,cl,ch,m)==0:ct['squared_cuts']+=1;continue
                if min(u-l,ch-cl)//m<100 and ct['divisions']<20000:
                    ys=(x for x in range(l,u+1,m) if Z%x==0) if u-l<=ch-cl else (
                        Z//y for y in range(cl,ch+1,m) if Z%y==0 and l<=Z//y<=u)
                    keep.extend((ix,ids,q,q,Z//q,Z//q,m) for q in ys)
                    ct['divisions']+=min(u-l,ch-cl)//m+1
                    continue
                keep.append((ix,ids,l,u,cl,ch,m))
    return stats,keep


def mass(rows, D, blocks, names, X, out):
    """Exact least ordinary top-up for each detected owner, already prepaid by D."""
    caps=B//(X*D)
    floor={}
    for p in names:
        c=R.C.valuation(D,p)
        for e in range(c+c%2,(B//X).bit_length()+1,2):
            upl=p**(e-c)
            if upl>caps:break
            z=R.C.sigma(p,e)
            if all(R.C.valuation(z,t)+R.C.valuation(out,t)<=h for t,h in rows.items()):
                floor[p]=upl;break
        else:
            raise AssertionError('affordable exponent loop did not terminate')
    if len(floor)!=len(names):return None
    parity=prod(parity_floor(z) for _,_,z in blocks)
    return X*D*prod(floor.values())*parity


def screen(rows, targets, extra=(), *, summary=True, layer='all'):
    assert __debug__ and len(set(targets)) == len(targets) and targets
    X,out,D=E.state(rows)
    assert all(p in rows and p>(B//X).bit_length()+1 for p in targets)
    assert all(rows[p]>R.C.valuation(out,p) for p in targets)
    names=known(rows,D,extra)
    odd=[p for p in names if R.C.valuation(D,p)%2]
    eu=1 if any(e%2 for e in rows.values()) else max([1,*[p for p in odd if p%4==1]])
    if X*D*prod(odd)>B*eu:return {'closed':True,'why':'odd'}
    blocks=peeled(rows,D,names)
    old=V.cost
    z=old(rows,targets,names,details=True)
    if z is None:return {'closed':False,'why':'empty_ordinary_options'}
    raw,worst,ordinary,_,gaps=z
    assert isinstance(raw,Fraction) and set(ordinary)==set(names)
    result=dict(targets=targets,gaps=gaps,owners=len(names),floor=len(str(raw.numerator//raw.denominator))-1,
                nonlin_floor=len(str(int(raw/worst)))-1,closed=False)
    if any(e%2 for e in rows.values()):return dict(result,closed=raw>B,why='fixed_euler')
    if raw<=B*worst or blocks is None:return dict(result,why='named_or_nonlinear_or_overlapping')
    F=mass(rows,D,blocks,names,X,out);assert F is not None
    pw=[[p**i for i in range(g+1)] for p,g in zip(targets,gaps)]
    coords=[]; ext=[]
    for ids in product(*(range(g+1) for g in gaps)):
        M=prod(xs[j] for xs,j in zip(pw,ids));q0=max(5,2*M-1);cap=int(B*M*M/raw)
        if q0<=cap:
            coords.append((ids,M,q0,cap))
            if q0<=B//F:ext.append((ids,M,q0,min(cap,B//F)))
    stats,keep=interior(D,blocks,coords)
    result.update(F_floor=len(str(F))-1,block_floors=[(p,d,len(str(Z))-1) for p,d,Z in blocks],
                  price_coordinates=len(coords),interior_stats=stats,interior=len(keep),exterior=len(ext))
    if not summary:result['interior_windows']=keep
    if not ext:return dict(result,closed=not keep)
    if len(targets)!=3 or layer=='first':return result
    def memo(r,t,o=(),*,details=False):
        assert r==rows and tuple(t)==tuple(targets) and set(o)==set(names) and details
        return z
    V.cost=memo
    try:
        state=(rows,targets,names)
        a=exterior_named(state=state)
        b=exterior_free(state=state)
        c=exterior_carrier(state=state,block_count=len(blocks))
        result.update(named_exterior=len(a['linear_named_exterior_open']),free_exterior=len(b['free_open']),
                      carrier_exterior=[(w['block'][1],w['pairs'],w['merged']) for w in c['carrier']],
                      closed=not keep and not a['linear_named_exterior_open'] and b['free_role_excluded'] and c['exterior_carrier_closed'])
    finally:
        V.cost=old
    return result


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group',choices=('h70','h38','roots'))
    parser.add_argument('which',type=int,nargs='*')
    parser.add_argument('--first',action='store_true')
    args=parser.parse_args()
    assert __debug__
    O.owner_registry=registry
    if args.group=='h70':
        it=((ab,list(ab),rows,(T,S,BASE[1])) for ab,rows in h70_rows())
    elif args.group=='h38':
        it=((x['row'],[x['row']],rows,(T,S,*sorted((p for p in rows if p>3000 and p not in (T,S)),key=lambda p:p**rows[p],reverse=True)[:1])) for x,rows,_ in h38_frozen())
    else:
        it=((h,[h],seed(h),(T,S)) for h in domain())
    for key,ids,rows,targets in it:
        if args.which and ids!=args.which and not(len(ids)==1 and ids[0] in args.which):continue
        z=screen(rows,targets,layer='first' if args.first else 'all')
        print(json.dumps(dict(key=key,**z)),flush=True)
