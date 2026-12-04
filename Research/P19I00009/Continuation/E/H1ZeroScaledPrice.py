"""Cheap uniform scaled-five envelope and scoped exact named receiver extension."""
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroScaled import census
from H1Zero65 import run as parent
from H1ZeroMarket import P,T,Q,B,sig_mod,small_data,max_power


def discounts(bases,outer,J,H,C,L):
    result={}
    for p in sorted(bases-set(P.F)-{3,5}):
        h=2; w=p*p; best=Fraction(1)
        while w<=outer:
            if sig_mod(p,h,3):
                j=P.return_t(p,h)
                z19=sig_mod(p,h,Q**(H+1)); z5=sig_mod(p,h,5**(C+1))
                if z19 and z5 and j<=J:
                    b=P.val(z19,Q); c=P.val(z5,5)
                    best=min(best,Fraction(w*w,(T**j*Q**b*L**c)**4))
            h+=2; w*=p*p
        if best<1:result[p]=best
    return result


def evaluate(L=125,es=(),joint=False):
    assert __debug__
    base=parent(); old=base['remaining']; assert len(old)==65
    if es:assert len(es)<=20 and len(es)==len(set(es)) and set(es)<=set(old)
    assert not joint or es
    outer=P.outer_capacity(); J,H=17,29; C=max_power(max_power(outer,3)+1,5)
    bases,diag=census(outer,J,H,C,L)
    if bases is None:return dict(scope=[18,1,0],cutoff=L,diagnostic=diag,complete=False)
    disc=discounts(bases,outer,J,H,C,L)
    rows=[]
    if joint:ps,rt=small_data()
    for e in es or old:
        fixed={**P.F,5:e}; X,Y,D=P.state(fixed)
        assert D%3 and Y%3
        qs=tuple(fixed); gaps=tuple(fixed[q]-P.val(Y,q) for q in qs)
        at=tuple(qs.index(q) for q in (T,Q,5))
        assert min(gaps)>=0 and gaps[at[0]]<=J and gaps[at[1]]<=H
        den=lambda u:prod(v**(4*u[i]) for v,i in zip((T,Q,L),at))
        raw=X*X*den(gaps)
        if not joint:
            lower=raw*prod(disc.values())
        else:
            known=tuple(P.divisors(D,rt))+{10:(12207031,),12:(305175781,)}.get(e,())
            assert len(known)==len(set(known)) and all(P.O.owner_registry()(q) and q not in fixed and D%q==0 for q in known)
            parity={p:(lambda v:v+v%2)(P.val(D,p)) for p in known}
            ar={**fixed,**parity}
            x=prod(p**u for p,u in ar.items()); y=prod(P.R.C.sigma(p,u) for p,u in ar.items())
            rough=P.strip(D,known)
            blocks=P.components([P.strip(b,(2,*fixed,*known)) for p,u in fixed.items() for b in P.cyclo(p,u+1)])
            assert prod(blocks)==rough and gcd(rt[0],rough)==1
            U=B//(x*rough*(P.CAP+1)**sum(isqrt(b)**2!=b for b in blocks))
            if not U or y>2*x:
                rows.append(dict(v5=e,closed=True,reason='mandatory'))
                continue
            mods=tuple(q**(a+1) for q,a in zip(qs,gaps))
            zero=(0,)*len(qs); dp={zero:1}
            for p in sorted((bases|set(known))-fixed.keys()-{3}):
                mandatory=p in parity
                h=parity.get(p,2); w=p**h
                lim=U*w if mandatory else U if D%p else B//X
                col={}
                while w<=lim:
                    if sig_mod(p,h,3):
                        res=tuple(sig_mod(p,h,m) for m in mods)
                        if all(res):
                            v=tuple(P.val(r,q) for r,q in zip(res,qs))
                            if mandatory or (w*w<den(v) and y*P.R.C.sigma(p,h)<=2*x*w):col.setdefault(v,w)
                    h+=2; w*=p*p
                nxt={} if mandatory else dp.copy()
                for a,w in dp.items():
                    for b,z in col.items():
                        v=tuple(i+j for i,j in zip(a,b))
                        if any(i>j for i,j in zip(v,gaps)):continue
                        zz=w*z
                        if v not in nxt or zz<nxt[v]:nxt[v]=zz
                dp=nxt
            if not dp:
                rows.append(dict(v5=e,closed=True,reason='empty market'))
                continue
            lower=raw*min(Fraction(w*w,den(v)) for v,w in dp.items())
        rows.append(dict(v5=e,closed=lower>B*B,floor=(len(str(lower.numerator//lower.denominator))-1)//2))
    return dict(scope=[18,1,0],parent=old,cutoff=L,joint=joint,complete=True,diagnostic=diag,rebates=len(disc),bases=len(bases),
                rows=rows,remaining=sorted(set(old)-{r['v5'] for r in rows if r['closed']}))


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('e',type=int,nargs='*');a.add_argument('--cutoff',type=int,default=125)
    a.add_argument('--joint',action='store_true')
    a.add_argument('--summary',action='store_true')
    x=a.parse_args(); z=evaluate(x.cutoff,x.e,x.joint)
    if x.summary and z['complete']:
        z['closed']=[r['v5'] for r in z.pop('rows') if r['closed']]
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
