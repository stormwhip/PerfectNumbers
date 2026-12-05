"""Extend the h72 exterior emitter proof by CRT, reciprocal windows and top-up.

Every missing/unfinished class is preserved explicitly; this is a scoped checker.
"""
from bisect import bisect_left, bisect_right
from collections import Counter
from functools import cache
from itertools import product
from math import gcd,lcm,prod,isqrt
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Roles import B,T,S,V,known,mass,peeled,interior,match_count,crt
from Low70 import prepare, P, F, K
from Scope import E,O,R
from LargeOrder import lift
from PairedPrice import root


def ceildiv(a,b): return -(-a//b)


def parity(z,k,cut=100001):
    """Exact lower bound on the least supporting odd-valuation prime in z."""
    if isqrt(z)**2==z:return 1
    return next((d for d in range(k+1,cut,k) if z%d==0 and R.C.valuation(z,d)%2),1+(cut-1)//k*k)


def rough(z,k,cut=100001):
    return next((r for r in range(k+1,cut,k) if z%r==0),1+(cut-1)//k*k)


def output(rows,targets,names):
    X,out,D=E.state(rows)
    z=V.cost(rows,targets,names,details=True)
    assert z is not None and z[0]>B*z[1] and not any(e%2 for e in rows.values())
    raw,_,_,_,gaps=z
    assert all(g>=0 for g in gaps)
    blocks=peeled(rows,D,names); assert blocks is not None
    primitive=tuple((p,d,Z) for p,d,Z in blocks if gcd(Z,d)==1)
    assert len(primitive)==len(blocks)
    F0=mass(rows,D,blocks,names,X,out)
    # Retain certified progressions when computing each independent odd top-up.
    from Emitter78 import parity_floor
    parity0=tuple(parity_floor(Z) for _,_,Z in blocks)
    odds=tuple(max(f,parity(Z,2*d)) for f,(_,d,Z) in zip(parity0,blocks))
    F0=F0//prod(parity0)*prod(odds)
    qcap=B//F0
    caps=tuple(B//(F0//(Z*f)) for (_,_,Z),f in zip(blocks,odds))
    pw=tuple(tuple(p**i for i in range(g+1)) for p,g in zip(targets,gaps))
    coords=[]; ext=[]
    for ids in product(*(range(g+1) for g in gaps)):
        M=prod(xs[j] for xs,j in zip(pw,ids));q0=max(5,2*M-1);cap=int(B*M*M/raw)
        if q0>cap:continue
        coords.append((ids,M,q0,cap))
        if q0<=qcap:ext.append((ids,M,q0,min(cap,qcap)))
    _,inside=interior(D,blocks,coords)
    named_open=[]
    for p in names:
        c=R.C.valuation(D,p); mu=None; options=[]
        for e in range(c+c%2,(B//X).bit_length()+1,2):
            up=p**(e-c)
            if up>B//(X*D):break
            sig=R.C.sigma(p,e)
            if any(R.C.valuation(sig,t)+R.C.valuation(out,t)>h for t,h in rows.items()):continue
            if mu is None:mu=up
            returns=tuple(R.C.valuation(sig,t) for t in targets)
            H=prod(xs[i] for xs,i in zip(pw,returns))
            options.append((up,sig,returns,p**e,H*H))
        assert mu is not None
        for up,sig,returns,cost,h2 in options:
            affordable=min(B//(F0//mu*up),sig)
            for ids,M,q0,qhi in ext:
                if q0>affordable or any(a+b>g for a,b,g in zip(ids,returns,gaps)):continue
                if raw*q0*cost<=B*M*M*z[2][p]*h2:
                    named_open.append((p,ids));break
    return dict(X=X,out=out,D=D,raw=raw,gaps=gaps,r=rows,ts=targets,names=names,blocks=blocks,pw=pw,
                coords=ext,interior=inside,named_open=named_open,odds=odds,caps=caps,F0=F0,qcap=qcap)


def project(data,*,qcut=256):
    gaps=data['gaps']; pw=data['pw']; raw=data['raw']; qcap=data['qcap']; caps=data['caps']
    env=[{} for _ in caps]; pair=[0]*len(caps); free_open=[]; free_trials=0
    # q0 may be increased only by an exhaustive complete prefix checked here.
    qcuts=0
    others=tuple(i for i in range(len(gaps)) if i!=1)
    def mapping(values,b):
        it=iter(values);return tuple(b if i==1 else next(it) for i in range(len(gaps)))
    for ids,M,q0,qhi in data['coords']:
        assert (q0+1)%(2*M)==0
        qi=q0
        for _ in range(qcut):
            if qi>qhi:break
            if all((qi+1)%(p**(j+1)) for p,j in zip(data['ts'],ids)) and gcd(qi,data['X']*data['D'])==1:
                # Only inexpensive universal divisibility filters here.
                if all(qi==r or qi%r for r in (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)):
                    break
            qi+=4*M
        q0=qi
        if q0>qhi:qcuts+=1;continue
        den=2*q0*q0; lo_f=raw*den/(3*B*M*M); lo=lo_f.numerator//lo_f.denominator+1
        hi=[(3*U-1)//den for U in (qcap,*caps)]
        if lo>max(hi):continue
        for others_idx in product(*(range(gaps[i]-ids[i]+1) for i in others)):
            A=prod(pw[i][j] for i,j in zip(others,others_idx));stop=gaps[1]-ids[1]+1
            first=bisect_left(pw[1],ceildiv(lo,A),0,stop)
            if first==stop:continue
            last=bisect_right(pw[1],hi[0]//A,0,stop)
            if last>first:
                H=A*pw[1][last-1]
                hiq=min(qhi,isqrt((3*qcap-1)//(2*A*pw[1][first])),isqrt(int(3*B*M*M*H/(2*raw))))
                cnt=max(0,(hiq-q0)//(4*M)+1)
                if cnt>500 or free_trials+cnt>10000:free_open.append((ids,others_idx,first,last,q0,hiq))
                else:
                    for q in range(q0,hiq+1,4*M):
                        free_trials+=1
                        if gcd(q,data['X']*data['D'])!=1 or any((q+1)%(p**(j+1))==0 for p,j in zip(data['ts'],ids)):continue
                        if pow(2,q-1,q)!=1:continue
                        free_open.append((ids,others_idx,first,last,q0,hiq));break
            for j,hi0 in enumerate(hi[1:]):
                last=bisect_right(pw[1],hi0//A,0,stop)
                for b in range(first,last):
                    pair[j]+=1;k=mapping(others_idx,b)
                    env[j][k]=min(q0,env[j].get(k,q0))
    return env,pair,free_open,free_trials,qcuts


@cache
def allowed(p,g,q,rough,k,cap):
    out=[]
    assert p>q.bit_length()+1 and gcd(p,k)==1
    for a in range(3,q.bit_length()+2,2):
        if (p-1)%a or rough**(a-1)>q:continue
        ra=lift(p,a,g);mod=p**g
        rr=tuple(sorted(crt(1,k,y,mod) for y in ra))
        first=rr[0] or k*mod
        if first<=min(cap,root(q,a-1)):out.append((a,rr))
    return tuple(out)


def carrier(data,j,env,*,budget=2000000,max_div=20000,early=False):
    _,d,Z=data['blocks'][j];U=data['caps'][j];f=data['odds'][j]
    k=2*d; r0=rough(Z,k); assert gcd(Z,k)==1
    assert all(p>U.bit_length()+1 and gcd(Z,p*k)==1 for p in data['ts'])
    pw=data['pw']; R0=R.C.valuation
    stat=Counter();open_=[]
    for ids,q in sorted(env.items()):
        W=U//q;H=prod(x[c] for x,c in zip(pw,ids));active=[(p,v) for p,v in zip(data['ts'],ids) if v]
        target=2*q*H//3
        minpay=max(target+1,r0*r0)
        if minpay>W:stat['input_cut']+=1;continue
        # If the output position forces top-up then r^e exceeds the full block.
        # All other blocks' parity payments remain reserved in U. The carrier's
        # own parity multiplier is not multiplied again here.
        topup=minpay>Z
        upper=min(Z,W//Z if topup else W)
        if upper<r0:stat['base_cut']+=1;continue
        options=[allowed(p,v,W,r0,k,upper) for p,v in active]
        for shape in product(*options):
            e=lcm(*(a for a,_ in shape))-1 if active else 2
            if r0**e>W:continue
            # e is the least possible exponent for these orders. If top-up is
            # known needed, an e-independent prepaid cap comes first.
            cap=min(upper,root(W,e));stat['shape']+=1
            stages=sorted((bisect_right(rr,cap),p**v,rr) for (p,v),(_,rr) in zip(active,shape))
            partial=[(1,k)]
            for stop,n,rr in stages:
                nex=[]
                for r,m in partial:
                    for t in rr[:stop]:
                        stat['crt']+=1
                        if stat['crt']>budget:return dict(d=d,complete=False,stats=stat,open=len(open_),remaining=open_[:20])
                        v=crt(r,m,t,n)
                        if v<=cap:nex.append((v,m*n))
                partial=nex
                if not partial:break
            for r,m in partial:
                lo=r+ceildiv(r0-r,m)*m;hi=r+(cap-r)//m*m
                if lo>hi:continue
                # For a stronger bound on the base, use the maximum possible
                # prepaid valuation given the local progression's lower bound.
                c=0;z=lo
                while z<=Z:z*=lo;c+=1
                if e>c:
                    cap2=root(W//Z,e-c) if W>=Z else 0
                    hi=min(hi,r+(cap2-r)//m*m)
                    if hi<lo:stat['topup_cut']+=1;continue
                recip=Z*pow(r,-1,m)%m
                for _ in range(4):
                    cl=recip+ceildiv(ceildiv(Z,hi)-recip,m)*m
                    ch=recip+(Z//lo-recip)//m*m
                    if cl>ch:break
                    lo=max(lo,r+ceildiv(ceildiv(Z,ch)-r,m)*m)
                    hi=min(hi,r+(Z//cl-r)//m*m)
                    if hi<lo:break
                else:
                    n=(hi-lo)//m+1;L=(ch-cl)//m+1
                    if min(n,L)>500 or stat['divisions']+min(n,L)>max_div:
                        if match_count(Z,lo,hi,cl,ch,m)==0:stat['square_cuts']+=1;continue
                        open_.append((ids,e,lo,hi,cl,ch,m));continue
                    stat['divisions']+=min(n,L)
                    vals=(x for x in range(lo,hi+1,m) if Z%x==0) if n<=L else (Z//x for x in range(cl,ch+1,m) if Z%x==0 and lo<=Z//x<=hi)
                    for x in vals:
                        # A hit is a divisor, not necessarily a prime or an
                        # emitter; retain it unless all its affordable lifts fail.
                        c=R0(Z,x)
                        if c<=0:continue
                        for h in range(e,W.bit_length()+1,e+1):
                            if x**h>W or x**max(0,h-c)>W//Z:break
                            if h%2 or x**h<=target:continue
                            z=R.C.sigma(x,h)
                            if any(R0(z,p)+R0(data['out'],p)>a for p,a in data['r'].items()):continue
                            if any(R0(z,p)!=v for p,v in zip(data['ts'],ids)):continue
                            open_.append((ids,h,x,x,Z//x,Z//x,m));break
                    continue
                stat['reciprocal_cuts']+=1
        if early and open_:return dict(d=d,complete=False,stats=stat,open=len(open_),remaining=open_[:20])
    return dict(d=d,complete=True,stats=stat,open=len(open_),remaining=open_[:20])


def run(e,*,targets='primary',budget=350000,early=False,project_only=False):
    from hashlib import sha256
    rows,q,es=prepare(2); assert e in es;rows[q]=e
    ts=(T,S,*( {'primary':(P,), 'secondary':(q,), 'both':(P,q)}[targets] ));_,_,D=E.state(rows)
    data=output(rows,ts,known(rows,D,(*F[2],*K.get((2,e),()))))
    env,pairs,remain,div,cuts=project(data)
    status=dict(scope=[12,70,P,2,q,e],targets=ts,gaps=data['gaps'],
                internal=len(data['interior']),named=len(data['named_open']),free=len(remain),free_div=div,qcuts=cuts,
                free_coordinates=len({col[0] for col in remain}),
                free_windows_sha256=sha256(json.dumps(remain,separators=(',',':')).encode('ascii')).hexdigest(),
                pairs=pairs,env=list(map(len,env)),parity=data['odds'])
    if project_only:return status,remain
    results=[]
    for j,one in enumerate(env):results.append(carrier(data,j,one,budget=budget,early=early))
    clean=not data['interior'] and not data['named_open'] and not remain and all(z['complete'] and not z['open'] for z in results)
    return dict(status,carriers=results,closed=clean),remain


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('child',type=int);ap.add_argument('--project',action='store_true');ap.add_argument('--free-windows',action='store_true')
    ap.add_argument('--early',action='store_true');ap.add_argument('--check',action='store_true');ap.add_argument('--budget',type=int,default=350000)
    ap.add_argument('--target',default='primary',choices=('primary','secondary','both'))
    a=ap.parse_args()
    status,remain=run(a.child,targets=a.target,budget=a.budget,early=a.early,project_only=a.project)
    print(json.dumps(status),flush=True)
    if a.free_windows:print(json.dumps(remain),flush=True)
    if a.check:assert status['closed']
