"""Multi-target generalization for exact nonramified receivers. All comparisons are integer.
Linear Euler is separately priced. A guard failure is UNKNOWN, never an absent row.
"""
import itertools,sys
from pathlib import Path
from functools import cache
from fractions import Fraction
from math import gcd,prod
sys.path.insert(0,str(Path(__file__).resolve().parent));from ExactState import R,O,state,B
from PairedPrice import root,lift,fermat,possible

def crt(x,m,y,n):return x+m*((y-x)*pow(m,-1,n)%n)

def small_rows(targets,gaps,e,cap):
    hi=root(cap,e);hits=set(); opts=[]
    for p,g in zip(targets,gaps):
        orders=[d for d in range(2,e+2) if (e+1)%d==0 and (p-1)%d==0]
        levels=[(1,(0,))]
        for j in range(1,g+1):
            rs=[r for d in orders for r in lift(p,d,j) if r<=hi]
            if not rs:break
            levels.append((p**j,rs))
        opts.append(levels)
    def go(i,x,m):
        if i==len(opts):
            if m>1 and possible(x,()) and x**e<m*m and fermat(x):hits.add(x)
            return
        for n,rs in opts[i]:
            for r in rs:
                z=crt(x,m,r,n) if n!=1 else x
                if z<=hi:go(i+1,z,m*n)
    go(0,0,1);return hits

@cache
def high(p,g,cap,degree,is_euler):
    out=set()
    for d in range(2,cap.bit_length()+2):
        if (p-1)%d:continue
        a=degree
        while a%2!=(1 if is_euler else 0) or (is_euler and a%4!=1):a+=1
        # max feasible floor; compute least affine length divisible by d.
        h0=next((v for v in range(a,a+4*d+1,4 if is_euler else 2) if (v+1)%d==0),None)
        if h0 is None or h0>cap.bit_length():continue
        rmax=root(cap,h0)
        if rmax<3:continue
        for j in range(1,g+1):
            rs=lift(p,d,j);m=p**j
            if min(rs)>rmax:break
            u=min(root(m**degree-1,h0),rmax)
            for r in rs:
                if r<=u and possible(r,()) and fermat(r):out.add(r)
    return out

def ratio(r,h,targets,gaps,rows,out):
    z=R.C.sigma(r,h)
    if any(R.C.valuation(z,p)+R.C.valuation(out,p)>e for p,e in rows.items()):return None
    m=prod(p**R.C.valuation(z,p) for p in targets);return Fraction(r**h,m*m)

def cost(rows,targets,hints=(),*,details=False):
    X,out,D=state(rows);cap=B//X;ext=cap//D;gaps=[rows[p]-R.C.valuation(out,p) for p in targets];assert len(set(targets))==len(targets) and min(targets)>cap.bit_length()+1
    has=any(e%2 for e in rows.values());n=len(targets);degree=2*n;Y=prod(p**g for p,g in zip(targets,gaps));owners={r:R.C.valuation(D,r) for r in set(O.primes(3000))|set(hints) if D%r==0};assert all(O.owner_registry()(r) for r in owners)
    ordcost={};special={}
    for r,c in owners.items():
        for e in range(c,cap.bit_length()+1):
            if r**(e-c)>ext:break
            if e%2 and (has or r%4!=1 or e%4!=1):continue
            z=ratio(r,e,targets,gaps,rows,out)
            if z is None:continue
            book=special if e%2 else ordcost;book[r]=min(book.get(r,z),z)
        if r not in ordcost:return None
    ex=set(rows)|owners.keys(); loss={};nl=Fraction(1)
    for eu in ((False,) if has else (False,True)):
        step=4 if eu else 2;first=5 if eu else 2; byheight={e:small_rows(targets,gaps,e,cap) for e in range(first,degree,step)};hs=set.union(set(),*(high(p,g,cap,degree,eu) for p,g in zip(targets,gaps)))
        for r in (hs|set.union(set(),*byheight.values()))-ex:
            if eu and r%4!=1:continue
            for e in range(first,cap.bit_length()+1,step):
                if (r.bit_length()-1)*e>=cap.bit_length() or r**e>cap:break
                if e<degree and r not in byheight[e]:continue
                z=ratio(r,e,targets,gaps,rows,out)
                if z is None or z>=1:continue
                if eu:nl=max(nl,1/z)
                else:loss[r]=max(loss.get(r,1),1/z)
    raw=Fraction(X*Y**2)*prod(ordcost.values())/prod(loss.values());worst=max([nl,*[ordcost[r]/s for r,s in special.items()]])
    if details:return raw,worst,ordcost,loss,gaps
    if has:return raw,raw,{}
    blocks=[R.C.sigma(r,e) for r,e in rows.items()];ref=Fraction(1);worst_m=1;src='none';top=max([1,*ordcost.values()]);
    for subset in itertools.product(*(range(g+1) for g in gaps)):
        m=prod(p**j for p,j in zip(targets,subset));q0=max(3,2*m-1);single=Fraction(m*m,q0)
        if single<=ref:continue
        if any(q0*((-Z)%m or m)<=Z for Z in blocks):ref=single;worst_m=subset;src='int'
        if q0<=ext:
            rr=min(single,Fraction(3*m*m*(Y//m),2*q0*q0)*top)
            if rr>ref:ref=rr;worst_m=subset;src='ext'
    return raw/worst,raw/ref,dict(worst=worst_m,position=src)
