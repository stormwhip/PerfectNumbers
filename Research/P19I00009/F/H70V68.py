"""Independent exact h70 owner-height 4/6/8 budget and disjoint emitter projection."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd,isqrt,prod
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
P=854308671269
FACT={4:(11,181,241,1151,405041871821,2381199103376877204150795161),
      6:(127,18974257,185181981979,871207608053770672186963075373932247187645768110911),
      8:(7,19,646981,4024507,40043070799,11149804207,40568503867246440231841,45235464401387197426890170664283552147)}


def analyse(B, heights, project_only=False):
    assert __debug__
    sys.path.insert(0,str(B))
    from Domain import E,O,R,registry,seed
    from Emitter78 import HINTS
    from H70 import EXTRA
    from BigPrime import PrimeRegistry
    from LargeOrder import lift
    from PairedPrice import losses, root
    from Linear import cost
    sys.path.insert(0,str(R.HERE.parent/'PairedAudit'))
    import Many
    T,S=R.T,R.SECOND[12]
    db=json.loads((HERE/'H70Registry.json').read_bytes()); inherited=json.loads((HERE/'H78V4Registry.json').read_bytes())
    assert db['schema']==inherited['schema']=='V22ECPP1' and not (db['ecpp'].keys() & inherited['ecpp'].keys())
    pool=db['ecpp'] | inherited['ecpp']
    assert set(map(int,pool))=={p for vals in FACT.values() for p in vals if p>=2**64}
    chain=PrimeRegistry(pool); frozen=registry()
    @cache
    def reg(q):return chain(q) if str(q) in pool else frozen(q)
    O.owner_registry=lambda:reg
    assert all(reg(q) for q in set((13,71,*[r for fs in FACT.values() for r in fs])))
    base=seed(70); assert set(heights)<={4,6,8} and set(heights)<=set(E.split(base,P))
    for height in heights:
        rows=base|{P:height}; X,out,D=E.state(rows); cap=R.B//X; ext=cap//D; v=R.C.valuation; sig=R.C.sigma
        assert prod(FACT[height])==sig(P,height) and all(out%p==0 for p in FACT[height])
        assert all(e%2==0 for e in rows.values()) and min(T,S)>cap.bit_length()+1
        assert all(reg(q) for q in rows)
        bank={p:v(D,p) for p in set(O.primes(3000))|set(HINTS)|set(EXTRA)|set(FACT[height]) if D%p==0}
        assert all(reg(q) for q in bank)
        if height==8:
            p1,p2=cost(rows,(T,S,P),tuple(bank)); assert min(p1,p2)>R.B
            independent=Many.check(0,P,height,(T,S,P),tuple(bank),override=rows)
            yield {'scope':[12,70,P,height],'closed':True,'owners':sorted(map(str,bank)),
                   'named_or_nonlinear_floor10':len(str(int(p1)))-1,
                   'generic_linear_floor10':len(str(int(p2)))-1,'independent_floor10':independent}
            continue
        g,k=(rows[p]-v(out,p) for p in (T,S)); tp=[T**i for i in range(g+1)]; sp=[S**i for i in range(k+1)]
        ordinary={}; special={}
        for q,c in bank.items():
            ordrows=[]; eulrows=[]
            for h in range(c,cap.bit_length()+1):
                pay=q**(h-c)
                if pay>ext:break
                if h%2 and h%4!=1 or h%2 and q%4!=1:continue
                z=sig(q,h)
                if any(v(z,p)+v(out,p)>e for p,e in rows.items()):continue
                i,u=v(z,T),v(z,S)
                price=Fraction(q**h,(tp[i]*sp[u])**2)
                (eulrows if h%2 else ordrows).append((i,u,pay,z,price))
            assert ordrows
            ordinary[q]=ordrows;special[q]=eulrows
        mins={q:min(x[4] for x in ls) for q,ls in ordinary.items()}
        topups={q:min(x[2] for x in ls) for q,ls in ordinary.items()}
        paid=prod(topups.values());prepaid=prod(p**c for p,c in bank.items()); Q=D//prepaid
        def strip(z):return z//prod(p**v(z,p) for p in rows.keys()|bank.keys())
        Z,W=strip(sig(T,12)),strip(sig(S,70)); assert Z*W==Q and gcd(Z,W)==1 and Z%13 and W%71
        def prem(z,d):
            if isqrt(z)**2==z:return 1
            return next((q for q in range(2*d+1,10001,2*d) if v(z,q)%2),10001)
        J,K=prem(Z,13),prem(W,71)
        caps=(R.B//(X*prepaid*paid*W*K),R.B//(X*prepaid*paid*Z*J)); cash=R.B//(X*D*paid*J*K)
        rawloss,loss,_,_=losses(T,S,g,k,cap,tuple(set(rows)|set(bank)),False)
        raw=Fraction(X*(tp[-1]*sp[-1])**2*prod(mins.values()),rawloss)
        cut=raw/R.B
        high=raw/loss; named=[raw*col[-1]/mins[q] for q,ls in special.items() for col in ls]; named_hits=sum(x<=R.B for x in named)
        internal=[]; named_ext=[]; free=0; free_exact=[]; counts=[0,0]; single=[0,0]; env=[{},{}]
        def crt(a,m,b,n):
            assert gcd(m,n)==1
            return (a+m*((b-a)*pow(m,-1,n)%n))%(m*n)
        for j,u in product(range(g+1),range(k+1)):
            M=tp[j]*sp[u]; q0=max(5,2*M-1); qmax=int(M*M/cut)
            if q0>qmax:continue
            for jblock,(block,d) in enumerate(((Z,13),(W,71))):
                qr=crt(-1,M,1,4*d); mod=4*d*M
                qmin=q0+(qr-q0)%mod
                cr=crt(-block,M,1,2*d) or (2*d*M)
                if qmin<=qmax and qmin*cr<=block:internal.append((j,u,d))
            if q0>cash:continue
            if any(i+j<=g and w+u<=k and q0<=min(R.B//(X*D*J*K*(paid//topups[p])*x),int(M*M*mins[p]/(cut*val)),z//((-z)%M or M))
                   for p,ls in ordinary.items() for i,w,x,z,val in ls):named_ext.append((j,u))
            lower=Fraction(2*q0*q0)*cut/(3*M*M)
            highs=tuple((3*n-1)//(2*q0*q0) for n in (cash,*caps))
            if lower>max(highs):continue
            for a,b in product(range(g-j+1),range(k-u+1)):
                H=tp[a]*sp[b]
                if H<lower:continue
                if H<=highs[0]:
                    free+=1
                    if height==4:
                        upper=min(qmax,cash,isqrt(min((3*cash-1)//(2*H),int(3*M*M*H/(2*cut)))))
                        bmax=(upper+1)//(2*M); bmax-=(bmax+1)%2
                        if bmax>=1:free_exact.append([j,u,a,b,str(bmax)])
                for i,(block,U) in enumerate(zip((Z,W),caps)):
                    if H>highs[i+1]:continue
                    counts[i]+=1
                    single[i]+=2*q0*H>3*block and 0<U//q0//block<H
                    env[i][a,b]=min(q0,env[i].get((a,b),q0))
        result={'scope':[12,70,P,height], 'block_floor10':[len(str(z))-1 for z in (Z,W)],'parity':[J,K],
                'gaps':[g,k],'raw_floor10':len(str(int(raw)))-1,'anonymous_nonlinear_floor10':len(str(int(high)))-1,
                'named_euler':named_hits,'internal':len(internal),'named_exterior':len(named_ext),'free_shapes':free,
                'block_shapes':counts,'single_shapes':single,'envelopes':[len(x) for x in env]}
        if height==4:
            result['internal_records']=internal
            result['free_records']=free_exact
            assert all(int(v)<=7 for _,_,_,_,v in free_exact)
            tests={(j,u,n) for j,u,_,_,v in free_exact for n in range(1,int(v)+1,2)}
            assert len(tests)==12
            result['free_fermat_tested']=len(tests)
            result['free_fermat_survivors']=sorted((j,u,n) for j,u,n in tests
                if (q:=2*tp[j]*sp[u]*n-1)==2 or pow(2,q-1,q)==1)
        if not project_only and high>R.B and not (named_hits or internal or named_ext or free) and counts==single:
            result['lifted']=lifted(T,S,(Z,W),caps,env,root,lift)
            result['closed']=not result['lifted']['pending']
        else: result['closed']=False
        yield result


def lifted(T,S,blocks,caps,env,root,lift):
    stats=Counter(); pending=[]
    @cache
    def roots(p,e,a):
        if not e:return (0,)
        assert p>a+1
        return tuple(r for d in range(3,a+2,2) if (a+1)%d==0 and (p-1)%d==0 for r in lift(p,d,e))
    for Z,U,profile,d in zip(blocks,caps,env,(13,71)):
        rough=next((r for r in range(2*d+1,100001,2*d) if Z%r==0),100001)
        for (i,u),q0 in profile.items():
            A,B=T**i,S**u; H=A*B; inv=pow(A,-1,B) if B>1 else 0
            assert 2*q0*H>3*Z and 0<U//q0//Z<H
            W=U//q0; hi0=W//Z
            for e in range(2,W.bit_length()+1,2):
                if rough**e>W:break
                lo=max(rough,root(2*q0*H//3,e)+1); hi=min(hi0,root(W,e))
                if lo>hi:continue
                n=lo; cmax=0
                while n<=Z:n*=lo;cmax+=1
                if e>cmax:hi=min(hi,root(hi0,e-cmax))
                if lo>hi:continue
                stats['height_boxes']+=1
                for a,b in product(roots(T,i,e),roots(S,u,e)):
                    stats['classes']+=1
                    r=a+A*((b-a)*inv%B) if B>1 else a
                    if lo<=r<=hi and r%(2*d)==1:
                        stats['interval']+=1
                        if Z%r==0:pending.append((d,i,u,e,str(r)))
    return dict(stats,pending=pending)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('heights',type=int,nargs='*',default=(6,8)); p.add_argument('--b-root',type=Path,default=HERE.parent/'B')
    p.add_argument('--check',action='store_true'); p.add_argument('--project-only',action='store_true'); a=p.parse_args()
    for z in analyse(a.b_root.resolve(),a.heights,a.project_only):
        print(json.dumps(z),flush=True)
        if a.check:assert z['closed']
