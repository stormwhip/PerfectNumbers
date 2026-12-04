"""Additive source-output valuations bought from independently reserved row price."""
from fractions import Fraction
from functools import cache
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroLagrange import prepare
from H1ZeroScaled import census
from H1ZeroMarket import P,T,B,max_power,small_data,sig_mod


PAIRS=((11,3221),(31,17351),(41,579281),(61,21491),(71,2221),(101,1381),(131,973001),
       (191,13001),(211,292661),(281,148961),(331,63601),(401,382861),(421,16561),
       (431,510101),(461,23971),(491,603791),(521,75571),(631,46601),(641,751481),(661,230611),(751,125731))


EXTRA20=((881,823241),(971,620351),(1021,332441),(19531,32009891))


def run(es=(24,20),L=1_048_576,*,parity_charge=False,trace=False,pairs=False,target20=False):
    assert __debug__ and es and len(es)==len(set(es))<=4
    parent=json.loads((HERE/'H1ZeroForcedFiveReceipt.json').read_bytes()); assert set(es)<=set(parent['remaining'])
    outer=P.outer_capacity(); C=max_power(max_power(outer,3)+1,5)
    pool,diag=census(outer,17,29,C,L)
    assert pool is not None
    ps,rt=small_data()
    ans=[]
    for e in es:
        z=prepare(e,L,pool,rt); assert z is not None
        pref,x,y,gaps,den,original=z
        fixed={**P.F,5:e}; X,Y,D=P.state(fixed)
        qs=tuple(fixed); mods=tuple(q**(h+1) for q,h in zip(qs,gaps))
        known=tuple(p for p,must,_ in original if must)
        parity={p:(lambda a:a+a%2)(P.val(D,p)) for p in known}
        rough=P.strip(D,known)
        blocks=P.components([P.strip(c,(2,*fixed,*known)) for p,h in fixed.items() for c in P.cyclo(p,h+1)])
        assert prod(blocks)==rough and gcd(rt[0],rough)==1
        U=B//(x*rough*(P.CAP+1)**sum(isqrt(v)**2!=v for v in blocks))
        assert not target20 or (pairs and es==(20,))
        pd=dict(PAIRS+(EXTRA20 if target20 else ())) if pairs else {}
        targets=set(pd.values()); paired=set(pd)|targets
        assert len(paired)==2*len(pd) and not paired&fixed.keys() and not paired&{2,3}
        assert all(P.O.owner_registry()(p) for p in paired)
        priced={p for p,_,_ in original}|paired
        excluded=priced|fixed.keys()|{2,3}
        registry=P.O.owner_registry()
        all_support=tuple(sorted(set(ps)-excluded))
        # Exact root-product extraction is cheaper than dividing every
        # sigma by every prime; include the full stock sieve.
        assert all(registry(p) and D%p for p in all_support)
        def make_tree(ps):
            if len(ps)==1:return (ps[0],None,None)
            a=make_tree(ps[:len(ps)//2]); b=make_tree(ps[len(ps)//2:])
            return a[0]*b[0],a,b
        tree=make_tree(all_support)
        def support(node,n):
            q,left,right=node
            g=gcd(q,n)
            if g==1:return
            if left is None:
                yield q
            else:
                yield from support(left,g)
                yield from support(right,g)
        limit_den=den(gaps)
        def returns(p,h):
            if not sig_mod(p,h,3):return None
            aa=tuple(sig_mod(p,h,m) for m in mods)
            if not all(aa):return None
            return tuple(P.val(a,q) for a,q in zip(aa,qs))
        @cache
        def available(q):
            # q is not in any priced or fixed column and has no prepaid
            # power in D. Prove price(q,h) >= q^h on its full exact domain.
            r=q*q; h=2
            while r<=U and r<limit_den:
                v=returns(q,h)
                if v is not None and r<den(v):return 0
                r*=q*q; h+=2
            # Upgrade to the full square price if elementary order tests
            # show zero return to all scaled receivers at every height.
            pmin=q*q; h=2
            while pmin<=U:
                v=returns(q,h)
                if v is not None and den(v)>1:return 1
                pmin*=q*q; h+=2
            return 2
        if parity_charge:
            # Precompute complete bounded occurrence census across original
            # price rows. Give a parity premium only if all occurrences of
            # q belong to a single source (alternative heights may overlap).
            owners={}
            for p,must,_ in original:
                h=parity.get(p,2); w=p**h
                lim=(U*w if must else U if D%p else B//X)
                while w<=lim:
                    v=returns(p,h)
                    if v is not None and (must or w*w<den(v)):
                        sig=P.R.C.sigma(p,h)
                        if must or y*sig<=2*x*w:
                            for q in support(tree,sig):
                                if q not in owners:owners[q]=p
                                elif owners[q]!=p:owners[q]=0
                    w*=p*p; h+=2
        @cache
        def collect(p,h):
            sig=P.R.C.sigma(p,h); charge=1
            for q in support(tree,sig):
                k=available(q)
                if k:
                    u=P.val(sig,q)
                    if parity_charge and owners[q]==p:u+=u%2
                    charge*=q**(k*u)
            tail=P.strip(sig,(2,3,*fixed,*priced))
            # Optional whole-block ownership only when the conservative
            # registry authenticates this remaining factor exactly.
            tail=P.strip(tail,tuple(support(tree,tail)))
            g=gcd(tail,D)
            while g>1:
                tail//=g; g=gcd(tail,D)
            if tail>1 and registry(tail):
                assert tail not in excluded and gcd(tail,D)==1
                k=available(tail)
                if k:charge*=tail**k
            return sig,charge
        cols=[]; charged=0
        def raw(p,*,full=False):
            must=p in parity
            h=parity.get(p,2); w=p**h
            lim=(U*w if must else U if D%p else B//X)
            while w<=lim:
                v=returns(p,h)
                if v is not None and (must or full or w*w<den(v)):
                    sig=P.R.C.sigma(p,h)
                    if must or y*sig<=2*x*w:yield v,w,h,sig
                w*=p*p;h+=2
        for p,must,_ in original:
            if p in paired:continue
            col={}
            for v,w,h,sig in raw(p):
                _,c=collect(p,h);a=w*w*c
                if must or a<den(v):
                    if v not in col or a<col[v][0]:col[v]=(a,h,c)
                    charged+=c>1
            if must or col:cols.append((p,must,col))
        if pairs:
            assert not parity_charge
            zero=(0,)*len(qs)
            for p,q in pd.items():
                pr=[(v,w,h,sig) for v,w,h,sig in raw(p)]
                qr=[(v,w,h,sig) for v,w,h,sig in raw(q,full=True)]
                if p not in parity:pr.append((zero,1,0,1))
                if q not in parity and D%q:qr.append((zero,1,0,1))
                col={}; qd=P.val(D,q)
                cache_q={}
                for v,w,h,sig in pr:
                    goal=qd+P.val(sig,q)
                    goal+=goal%2
                    if goal not in cache_q:
                        cc={}
                        for vv,ww,hh,ss in qr:
                            if hh<goal:continue
                            # Target output charge is not needed for safety;
                            # omitting it avoids factoring every positive-cost
                            # target height before local dominance compression.
                            a=ww*ww
                            if vv not in cc or a<cc[vv]:cc[vv]=a
                        cache_q[goal]=cc
                    c=collect(p,h)[1] if h else 1
                    for vv,b in cache_q[goal].items():
                        ss=tuple(i+j for i,j in zip(v,vv))
                        if any(i>j for i,j in zip(ss,gaps)):continue
                        a=w*w*c*b
                        if ss not in col or a<col[ss][0]:col[ss]=(a,h,c)
                # An omitted block is represented by its explicit (0,1)
                # row only if both sources may be absent.
                cols.append((p,True,col))
        # market squares its incoming product, so use a local exact
        # squared-price DP instead: charges can have odd exponents.
        values={(0,)*len(qs):(1,())}; work=0
        for p,must,col in cols:
            d={} if must else values.copy()
            for v,(a,path) in values.items():
                for w,(c,h,charge) in col.items():
                    work+=1
                    if work>2_000_000:break
                    vv=tuple(i+j for i,j in zip(v,w))
                    if all(i<=j for i,j in zip(vv,gaps)):
                        val=a*c
                        if vv not in d or val<d[vv][0]:d[vv]=(val,path+((p,h,w,charge),))
                if work>2_000_000:break
            if work>2_000_000:break
            values=d
        if work>2_000_000:
            ans.append(dict(v5=e,closed=False,status='work cap')); continue
        if not values:
            ans.append(dict(v5=e,closed=True,status='empty')); continue
        ratio,path=min((Fraction(a,den(v)),path) for v,(a,path) in values.items())
        lb=pref*ratio
        row=dict(v5=e,closed=lb>B*B,floor=(len(str(lb.numerator//lb.denominator))-1)//2,
                 charged=charged,support_checks=available.cache_info().currsize)
        if trace:row['trace']=[(p,h,v,len(str(charge))-1) for p,h,v,charge in path]
        ans.append(row)
    return dict(scope=parent['scope'],scale=L,diagnostic=diag,rows=ans)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('e',nargs='*',type=int)
    a.add_argument('--parity-charge',action='store_true'); a.add_argument('--trace',action='store_true')
    a.add_argument('--pairs',action='store_true'); a.add_argument('--target20',action='store_true')
    x=a.parse_args(); print(json.dumps(run(tuple(x.e) or (24,20),parity_charge=x.parity_charge,trace=x.trace,pairs=x.pairs,target20=x.target20),sort_keys=True,separators=(',',':')))
